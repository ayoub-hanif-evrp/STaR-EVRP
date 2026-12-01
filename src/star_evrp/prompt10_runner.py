
"""Resumable, case-keyed supplementary runs against immutable archival inputs."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter, process_time
import importlib.metadata
import os
import platform
import sys
import traceback
from types import ModuleType

import yaml

from star_evrp.budget import BudgetConfig
from star_evrp.competitive_search import _score, optimize
from star_evrp.phase3 import _route, read_bundle, validation, plan_details
from star_evrp.phase4_results import canonical, file_sha, git, indexed, plan_link, read_json, require, sha, audit_validation
from star_evrp.phase5_experiments import case_inputs, write_batch
from star_evrp.phase6_archive import now, roster, write_json
from star_evrp.route_validator import validate_repair
from star_evrp.scenario_tapes import z_tape_for_route
from star_evrp.timing import RouteTiming


ARCHIVE = "1ad987a328679263e5d8ba40330ffe1a11409db1"
FROZEN = "c657aa69d55178c85b4759475933b36d1bcc2181"
MIN, PROD, NAS, NPP, PROD_NPP = "STaR-MIN", "STaR-PROD", "STaR-NAS", "STaR-NPP", "STaR-PROD-NPP"
MODES = (MIN, PROD)
BASELINES = ("CON", "MWR", "QBR")
MODELS = dict(zip(BASELINES, ("B0", "B1", "B2"), strict=True))
STAGES = ("smoke", "e1dev", "e1", "e2", "e3", "sample", "e4", "e5")
SOURCE_FILES = (
    "configs/prompt10.yaml", "docs/PROMPT10_EXPERIMENT_PROTOCOL.md", "src/star_evrp/competitive_search.py",
    "src/star_evrp/prompt10_screening.py", "src/star_evrp/prompt10_runner.py", "scripts/run_prompt10_experiments.py",
)
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")


def stem(case):
    return f'{case["parent_key"]}__{case["variant"]}'


def load_config(root):
    return yaml.safe_load((root/"configs/prompt10.yaml").read_text(encoding="utf-8"))


@lru_cache(maxsize=2)
def lineage(archive):
    f = read_json(archive/"results/phase3/manifests/freeze.json")
    prov = read_json(archive/"results/phase3/processed/provenance.json")
    p5 = read_json(archive/"results/phase5/audit/final_gate.json")
    protocol = read_json(archive/"results/phase5/manifests/protocol.json")
    token = sha(canonical(f))
    require(f["commit"] == FROZEN and token == prov["freeze"] == protocol["freeze_digest"], "Archive lineage mismatch")
    return f, token, {3: prov["raw"], 5: p5["file_sha256"]}, sha(canonical(protocol))


def archive_pairs(archive, case, original, profile="c64", *, ablation=False):
    part = case["partition"]
    phase = 5 if ablation or part == "development" else 3
    leaf = "ablations" if ablation else ("development" if phase == 5 else profile)
    base = archive/f"results/phase{phase}"
    f, token, hashes, phase5_token = lineage(archive)
    rows = {}
    for path in sorted((base/"raw"/leaf).glob(f"{stem(case)}__*.json.gz")):
        key = path.relative_to(base).as_posix()
        plan_path = base/key.replace("raw/", "plans/", 1)
        for item in (path, plan_path):
            require(file_sha(item) == hashes[phase][item.relative_to(base).as_posix()], f"Historical hash: {item}")
        raw = read_bundle(path)
        context = raw["context"]
        plans = read_bundle(plan_path, context)["rows"]
        require(context["profile"] == profile and context["instance_sha256"] == case["instance_sha256"] and
                context["stations_sha256"] == case["stations_sha256"], "Archive context differs")
        require((context["case"], context["freeze"]) == (stem(case), token) if phase == 3 else
                (context["parent"], context["variant"], context["partition"], context["protocol"]) ==
                (case["parent_key"], case["variant"], part, phase5_token), "Wrong archive case or protocol")
        for record, plan in zip(raw["rows"], plans, strict=True):
            rid, code = record["route_id"], record["method"]
            require((rid, code) == (plan["route_id"], plan["method"]) and (rid, code) not in rows,
                    "Duplicate or misaligned historical pair")
            plan_link(record, plan, original[rid])
            cfg = f["config"]
            audit_validation(record["validation"], cfg["validation_seed"],
                             (case["parent_key"], case["variant"], rid), cfg, plan["zero_wait_completion"])
            rows[rid, code] = (record, plan, path.relative_to(archive).as_posix())
    return rows


def finite_scenario_stop(work, limits):
    if work["elapsed_seconds"] >= limits["wall_seconds"]:
        return "wall"
    if work["candidates_evaluated"] >= limits["max_candidate_evals"]:
        return "candidate_cap"
    if work["scenarios_evaluated"] >= limits["max_scenario_evals"]:
        return "draw_cap"
    if work["generated"] >= limits["max_candidate_evals"]*10:
        return "generation_cap"
    return "archival_residual_or_exhaustion"


def physical(instance, source, plan, physics):
    route = _route(plan)
    trace = validate_repair(instance, source, route, physics)
    if "zero_wait_completion" in plan:
        require(abs(trace.end_clock-plan["zero_wait_completion"]) <= 1e-8, "Archived deterministic clock drift")
    return route, trace


def row_info(case, rid, method, target, profile, samples, original_visits, condition="nominal", repeat=None):
    return dict(parent=case["parent_key"], variant=case["variant"], family=case["family"], partition=case["partition"],
                route_id=rid, method=method, target=target, profile=profile, samples=samples, source_visits=original_visits,
                condition=condition, repeat=repeat, completeness="complete")


def search(instance, physics, source, method, cfg, profile, samples, target, observer=None, wall_override=None):
    definition = cfg["profiles"][profile]
    limits = {**definition["limits"]}
    if wall_override is not None:
        limits["wall_seconds"] = wall_override
    settings = dict(seed=definition["seed"], samples=samples, target=target, nearby=cfg["nearby_stations"])
    mode = "product" if method in (PROD, PROD_NPP) else "min"
    if method == NAS:
        mode = "off"
    start, cpu = perf_counter(), process_time()
    result = optimize(instance, physics, source, MODELS.get(method, "STaR"), BudgetConfig(**limits),
                      **settings, screening=mode, independent_waits=True,
                      progressive=method not in (NPP, PROD_NPP), screen_observer=observer)
    wall, cpu = perf_counter()-start, process_time()-cpu
    work = result.budget
    require(work["candidates_evaluated"] == work["deterministic_checks"] <= limits["max_candidate_evals"] and
            work["scenarios_evaluated"] <= limits["max_scenario_evals"] and
            work["generated"] <= 10*limits["max_candidate_evals"], "Search counters exceeded frozen limits")
    return result, wall, cpu, limits, mode


def fresh_row(instance, physics, source, spec, cfg, result_tuple, commit, cache=None):
    result, wall, cpu, limits, mode = result_tuple
    start = perf_counter()
    route = result.route
    trace = validate_repair(instance, source, route, physics)
    plan = dict(route_id=source.route_id, method=spec["method"],
                **plan_details(instance, source, route, trace, RouteTiming.from_trace(instance, trace, physics)))
    validation_cfg = {**cfg, "target": spec["target"]}
    fp = plan["fingerprint"]
    if cache is None or fp not in cache:
        outcome = validation(instance, route, trace, physics, validation_cfg, scalar=True)
        if cache is not None:
            cache[fp] = outcome
        validation_provenance = "fresh_scalar_checked"
    else:
        outcome = cache[fp]
        validation_provenance = "same_plan_same_tape_reused"
    audit_validation(outcome, cfg["validation_seed"], (spec["parent"], spec["variant"], spec["route_id"]),
                     validation_cfg, trace.end_clock)
    return dict(spec, source_commit=commit, provenance="fresh", plan=plan, plan_sha256=sha(canonical(plan)),
                validation=outcome, validation_provenance=validation_provenance, validation_seconds=perf_counter()-start,
                work=result.budget, wall_seconds=wall, cpu_seconds=cpu, limits=limits, screening=mode,
                search_law="independent_lognormal", validation_model=dict(scale=1, sigma=1, rho=0),
                search_seed=cfg["profiles"][spec["profile"]]["seed"], validation_seed=cfg["validation_seed"],
                prefix=spec["samples"]//4 if spec["method"] in MODES else 0, search_score=list(result.score),
                moves=result.moves, termination=result.termination, screen_rejections=result.screen_rejections,
                prefix_rejections=result.prefix_rejections, deterministic_rejections=result.deterministic_rejections,
                denied_draw_requests=result.denied_draw_requests, invalid_screen_bounds=result.invalid_screen_bounds)


def archived_row(record, plan, path, spec, cfg, *, reaggregate=False):
    definition = cfg["profiles"][spec["profile"]]
    work, outcome = record["work"], record["validation"]
    limits = definition["limits"]
    require(work["candidates_evaluated"] <= limits["max_candidate_evals"] and
            work["scenarios_evaluated"] <= limits["max_scenario_evals"], "Unexpected archived work")
    return dict(spec, source_commit=ARCHIVE, source=path, provenance="archive_reattainment" if reaggregate else "archive",
                plan=plan, plan_sha256=record["plan_sha256"], validation=dict(outcome,attained=outcome["wilson95_lower_one_sided"]>=spec["target"]),
                validation_provenance="verified_archive", validation_seconds=record["validation_seconds"], work=work,
                cpu_seconds=record["cpu_seconds"], wall_seconds=work["elapsed_seconds"], limits=limits,
                screening="off" if spec["method"] == NAS else ("min" if spec["method"] in (MIN,NPP) else "not_applicable"),
                search_law="independent_lognormal", validation_model=dict(scale=1,sigma=1,rho=0),
                search_seed=definition["seed"], validation_seed=cfg["validation_seed"],
                prefix=spec["samples"]//4 if spec["method"] in (MIN,NAS) else 0, search_score=record["search_score"],
                moves=record["accepted_moves"], termination=("original_route" if spec["method"]=="CON" else finite_scenario_stop(work,limits)),
                screen_rejections=record["screen_rejections"], prefix_rejections=record["prefix_rejections"],
                deterministic_rejections=None, denied_draw_requests=None, invalid_screen_bounds=None)


def specs(stage, conf):
    if stage in ("e1dev", "e1"):
        return [(m, .95, "c64", 512) for m in (*MODES,NAS)]
    if stage == "smoke":
        return [(m,t,"c64",512) for t in conf["targets"] for m in (*MODES,"MWR","QBR")]
    if stage == "e2":
        return [(m,t,"c64",512) for t in conf["targets"] for m in (*BASELINES,*MODES)]
    if stage == "e3":
        return [(m,.95,p,512) for p in conf["budget_profiles"] for m in MODES]
    if stage == "sample":
        return [(m,.95,"c64",n) for n in conf["sample_sizes"] for m in MODES]
    if stage == "e4":
        return [(m,.95,"c64",512) for m in (*BASELINES,*MODES)]
    if stage == "e5":
        return [(m,.95,"c64",512) for m in (MIN,PROD,NPP,PROD_NPP)]
    raise ValueError(stage)


@lru_cache(maxsize=2)
def frozen_optimizer(archive):
    name = "_star_prompt10_verified_frozen_competitive_search"
    module = ModuleType(name)
    sys.modules[name] = module
    source = git(archive,"show",f"{FROZEN}:src/star_evrp/competitive_search.py")
    require(sha(source)==lineage(archive)[0]["git_blob_sha256"]["src/star_evrp/competitive_search.py"],
            "Frozen executable blob mismatch")
    exec(compile(source, f"{FROZEN}:competitive_search.py", "exec"), module.__dict__)
    return module.optimize


def run_case(archive, out, stage, case, matrix, conf, context, *, warmup=False):
    checkpoint = out/"raw"/stage/(stem(case)+".json.gz")
    if checkpoint.exists():
        saved = read_bundle(checkpoint, context)["rows"]
        return dict(case=stem(case), rows=len(saved["metrics"]), resumed=True, **saved["counts"])
    started = now()
    f, token, _, _ = lineage(archive)
    cfg = f["config"]
    instance, physics, original, rids, _ = case_inputs(archive, case, cfg, token)
    count = dict(routes=len(original), exposed=len(rids), no_charge=len(original)-len(rids))
    rows, events, parity = [], [], []
    if stage == "smoke":
        rids = rids[:1]
    if stage == "e5" and warmup and rids:
        for mid in rids[:2]:
            for method, target, profile, samples in matrix:
                search(instance, physics, _route(original[mid]), method, cfg, profile, samples, target)
    stations = instance.station_attributes
    visits = {rid:sum(s["node_id"] in stations for s in original[rid]["stops"]) for rid in rids}
    probe = {rid for rid in rids if visits[rid]>=2}
    probe = set(sorted(probe)[:conf["audit_routes_per_development_case"]])
    historical = {}
    if stage in ("e1dev", "e1", "e2", "e4", "e5"):
        historical["c64"] = archive_pairs(archive, case, original)
    if stage in ("e1dev", "e1", "e5"):
        historical["ablation"] = archive_pairs(archive, case, original, ablation=True)
    if stage == "e3":
        for profile in {item[2] for item in matrix} - {"c64"}:
            historical[profile] = archive_pairs(archive, case, original, profile)
    previous = {}
    if stage in ("e2","e3","e4","sample"):
        first = "e1dev" if stage=="sample" else "e1"
        prevpath = out/"raw"/first/(stem(case)+".json.gz")
        previous = indexed(read_bundle(prevpath)["rows"]["metrics"],lambda r:(r["route_id"],r["method"]))
    for route_index, rid in enumerate(rids):
        source = _route(original[rid])
        if stage == "e5":
            staged = []
            for repeat in range(conf["timing_repeats"]):
                shift = (route_index+repeat) % len(matrix)
                for position, (method,target,profile,samples) in enumerate(matrix[shift:]+matrix[:shift]):
                    spec = row_info(case,rid,method,target,profile,samples,visits[rid],repeat=repeat)
                    timed = search(instance,physics,source,method,cfg,profile,samples,target)
                    staged.append((dict(spec,order_position=position),timed))
            cache = {}
            for spec, timed in staged:
                rows.append(fresh_row(instance,physics,source,spec,cfg,timed,context["commit"],cache))
            # Preserve the distinct historical timing controls in the same case bundle as reference rows.
            for method, label, group, code in ((MIN,"historical_c64","c64","STaR"),
                                                  (NPP,"historical_c64","ablation","STaR_NPP")):
                old = historical[group][rid,code]
                physical(instance,source,old[1],physics)
                s = row_info(case,rid,method,.95,"c64",512,visits[rid],condition=label)
                rows.append(archived_row(*old,s,cfg))
            continue
        for method,target,profile,samples in matrix:
            spec = row_info(case,rid,method,target,profile,samples,visits[rid])
            old = None
            if method==NAS:
                old = historical["ablation"][rid,"STaR_NAS"]
            elif stage in ("e2","e4") and method in BASELINES and (method!="QBR" or target==.95):
                old = historical["c64"][rid,MODELS[method]]
            elif stage=="e3" and method==MIN and profile!="c64":
                old = historical[profile].get((rid,"STaR"))
            if old is not None:
                physical(instance,source,old[1],physics)
                row = archived_row(*old,spec,cfg,reaggregate=target!=.95)
            elif previous and method in MODES and target==.95 and profile=="c64" and samples==512:
                row = dict(previous[rid,method], provenance="prompt10_reuse", source=f"raw/{first}/{stem(case)}.json.gz")
            else:
                watched = []
                def observe(route, entry, marginals, minimum, product, incumbent):
                    if len(watched)<conf["audit_candidates_per_route"]:
                        watched.append((route,entry,marginals,minimum,product,incumbent))
                timed = search(instance,physics,source,method,cfg,profile,samples,target)
                row = fresh_row(instance,physics,source,spec,cfg,timed,context["commit"])
                if stage=="smoke" and method==MIN and target==.95:
                    original_search = frozen_optimizer(archive)(instance,physics,source,"STaR",
                        BudgetConfig(**cfg["profiles"][profile]["limits"]), seed=row["search_seed"],
                        samples=samples,target=target,nearby=cfg["nearby_stations"])
                    require(original_search.route.stops==timed[0].route.stops and original_search.score==timed[0].score and
                            original_search.moves==timed[0].moves and all(original_search.budget[k]==row["work"][k] for k in
                            ("generated","scenarios_evaluated","candidates_evaluated","cache_hits","screen_checks")),
                            "Frozen default diverged on smoke")
                    parity.append(dict(spec,frozen_default_matches=True))
                if stage=="e1dev" and rid in probe and method==PROD:
                    # Dedicated unmeasured audit rerun. Only retain the first prespecified rejections.
                    debug, *_ = search(instance,physics,source,method,cfg,profile,samples,target,observe)
                    for route,entry,marginals,minimum,product,incumbent in watched:
                        tape = z_tape_for_route(row["search_seed"],instance,route,"opt",samples)
                        success,end = entry.timing.evaluate(entry.timing.waits(tape))
                        score = _score(route,float(success.mean()),float(end.mean()),target)
                        events.append(dict(spec,marginals=marginals,minimum=minimum,product=product,
                                           min_rejected=False,product_rejected=True,incumbent=list(incumbent),
                                           successes=int(success.sum()),audit_draws=samples,empirical_attained=score[1]==1,
                                           strict_gain=score>incumbent,candidate_stops=[asdict(s) for s in route.stops],
                                           audit_trajectory_matches=(debug.route.stops==timed[0].route.stops)))
                if stage in ("e1dev","e1") and method==MIN:
                    raw, plan, path = historical["c64"][rid,"STaR"]
                    parity.append(dict(spec, source=path, plan_equal=row["plan"]["stops"]==plan["stops"],
                                       validation_equal=row["validation"]==raw["validation"],
                                       score_equal=row["search_score"]==raw["search_score"],
                                       counters_equal=all(row["work"][k]==raw["work"][k] for k in (
                                           "candidates_evaluated","generated","scenarios_evaluated","screen_checks","cache_hits")),
                                       fresh_wall=row["termination"]=="wall",
                                       archived_wall=raw["work"]["elapsed_seconds"]>=cfg["profiles"]["c64"]["limits"]["wall_seconds"]))
            rows.append(row)
            if stage=="e4":
                route, trace = physical(instance,source,row["plan"],physics)
                match = old if method=="CON" else historical["c64"].get((rid,"STaR")) if method==MIN else None
                for condition, model in cfg["stress"].items():
                    matching = match is not None and row["plan"]["stops"]==match[1]["stops"] and condition in match[0]["stress"]
                    start = perf_counter()
                    evaluation = match[0]["stress"][condition] if matching else validation(
                        instance,route,trace,physics,cfg,stress=model,scalar=True)
                    audit_validation(evaluation,cfg["stress_seed"],(case["parent_key"],case["variant"],rid),cfg,trace.end_clock)
                    if matching:
                        require(evaluation == validation(instance,route,trace,physics,cfg,stress=model,scalar=True),
                                "Archived fixed-plan stress replay differs")
                    # Work fields continue to describe the fixed plan's original search, not the stress replay.
                    rows.append(dict(row,condition=condition,validation=evaluation,validation_seed=cfg["stress_seed"],
                                     validation_model=model,validation_seconds=perf_counter()-start,
                                     validation_provenance="archive_replayed" if matching else "fresh_fixed_plan_scalar_checked",
                                     source_stress=match[2] if matching else None))
    completed = dict(metrics=rows, audit=events, parity=parity, counts=count, started=started, finished=now())
    if stage == "smoke":
        mwr = [row for row in rows if row["method"] == "MWR"]
        if mwr:
            reference = mwr[0]
            require(all(row["plan"]["stops"]==reference["plan"]["stops"] and row["search_score"]==reference["search_score"]
                        and row["validation"]["successes"]==reference["validation"]["successes"] for row in mwr),
                    "Mean-wait surrogate changed with the target on the smoke fixture")
    write_batch(checkpoint, context, completed)
    return dict(case=stem(case),rows=len(rows),resumed=False,**count)


def environment():
    return dict(python=platform.python_version(),os=platform.platform(),processor=platform.processor(),
                logical_cores=os.cpu_count(),dependencies={k:importlib.metadata.version(k) for k in (
                "numpy","scipy","matplotlib","PyYAML","pillow","pytest")},
                numerical_threads={k:os.environ.get(k) for k in THREADS})


def source_hashes(root):
    return {p:file_sha(root/p) for p in SOURCE_FILES}


def cohort(archive, stage):
    split = "development" if stage in ("smoke","e1dev","sample","e5") else "holdout"
    items = sorted((r for r in roster(archive) if r["partition"]==split),
                   key=lambda r:(r["family"],r["parent_key"],r["variant"]))
    if stage == "smoke":
        eligible = [case for case in items if next((archive/"results/phase5/raw/development").glob(
            f"{stem(case)}__*.json.gz"),None) is not None]
        return list({r["family"]:r for r in reversed(eligible)}.values())[::-1]
    require(len(items)==(24 if split=="development" else 96),"Incorrect case count")
    return items


def ready_to_freeze(root, archive, out):
    smoke=read_json(out/"checks/smoke.json")
    require(smoke["status"]=="complete" and len(smoke["cases"])==6 and all(c["rows"]==12 for c in smoke["cases"]),
            "Six-family, three-target smoke incomplete")
    parity = []
    for case in cohort(archive,"e1dev"):
        b=read_bundle(out/"raw/e1dev"/(stem(case)+".json.gz"))
        require(b["context"]["source_hashes"]==source_hashes(root),"Development used different code")
        parity.extend(b["rows"]["parity"])
    require(len(parity)==570 and all(p["plan_equal"] and p["validation_equal"] and p["score_equal"] and p["counters_equal"]
                                    or p["fresh_wall"] or p["archived_wall"] for p in parity),
            "Development divergence not attributable to a wall guard")
    freeze_path=out/"checks/registered_holdout.json"
    current=dict(registered=now(),source_hashes=source_hashes(root),base=git(root,"rev-parse","HEAD").decode().strip(),
                 parity_rows=len(parity),archive=ARCHIVE,frozen=FROZEN)
    if freeze_path.is_file():
        old=read_json(freeze_path)
        require(old["source_hashes"]==current["source_hashes"],"Cannot silently replace the holdout freeze")
        return old
    write_json(freeze_path,current)
    return current


def execute(root, archive, out, stage, *, methods=(), profiles=(), targets=(), workers=None):
    require(git(archive,"rev-parse","HEAD").decode().strip()==ARCHIVE,"Use the detached read-only research archive")
    require(git(root,"rev-parse","star-phase3-freeze-v1^{}").decode().strip()==FROZEN,"Freeze tag drift")
    conf = load_config(root)
    f, token, _, _ = lineage(archive)
    require(yaml.safe_load((root/"configs/phase3_frozen.yaml").read_text(encoding="utf-8"))==f["config"], "Active frozen YAML differs")
    pre=read_json(out/"checks/preflight.json")
    require(file_sha(root/"docs/PROMPT10_EXPERIMENT_PROTOCOL.md")==pre["protocol_sha256"]
            and file_sha(root/"configs/prompt10.yaml")==pre["config_sha256"],"Protocol drift")
    require(conf["wait_law"]=="independent_lognormal","Product disabled for dependent search")
    locked = source_hashes(root)
    commit = git(root,"rev-parse","HEAD").decode().strip()
    if stage not in ("smoke","e1dev"):
        freeze=read_json(out/"checks/registered_holdout.json")
        require(locked==freeze["source_hashes"],"Changed registered holdout implementation")
        commit=freeze["base"]
    matrix = [row for row in specs(stage,conf) if (not methods or row[0] in methods) and
              (not targets or row[1] in targets) and (not profiles or row[2] in profiles)]
    require(matrix,"Empty experiment filter")
    # Distinct namespaces prevent partial matrices from being taken for full cohorts.
    if methods or profiles or targets:
        out=out/"filtered"/sha(canonical([stage,matrix]))[:16]
    cases = cohort(archive,stage)
    n_workers = 1 if stage in ("smoke","e5") else workers or conf["workers"]
    base=dict(stage=stage,freeze=token,archive=ARCHIVE,commit=commit,source_hashes=locked,matrix=[list(x) for x in matrix],
              workers=n_workers,environment=environment())
    failures, complete = [], []
    start = now()
    if n_workers==1:
        for index,case in enumerate(cases):
            try:
                complete.append(run_case(archive,out,stage,case,matrix,conf,dict(base,case=stem(case)),warmup=index==0))
                print(stage, complete[-1], flush=True)
            except Exception:
                failures.append(dict(case=stem(case),error=traceback.format_exc()))
                print(failures[-1]["error"],flush=True)
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            future = {pool.submit(run_case,archive,out,stage,case,matrix,conf,dict(base,case=stem(case))):stem(case)
                      for case in cases}
            for task in as_completed(future):
                try:
                    complete.append(task.result())
                    print(stage,complete[-1],flush=True)
                except Exception:
                    failures.append(dict(case=future[task],error=traceback.format_exc()))
                    print(failures[-1]["error"],flush=True)
    stage_report = dict(base,start_utc=start,end_utc=now(),cases=sorted(complete,key=lambda r:r["case"]),errors=failures,
                        status="complete" if len(complete)==len(cases) and not failures else "incomplete")
    write_json(out/"checks"/f"{stage}.json",stage_report)
    require(not failures, f"{stage}: {len(failures)} failed cases; see checkpoint and error report")
    return stage_report
