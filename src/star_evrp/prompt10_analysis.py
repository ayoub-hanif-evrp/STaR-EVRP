
"""Reconcile the saved experiment cohorts and generate supplementary evidence."""

from collections import Counter
from statistics import fmean, median

import numpy as np

from star_evrp.phase3 import read_bundle
from star_evrp.phase4_results import bootstrap, canonical, grouped, indexed, read_json, require, sha
from star_evrp.phase6_archive import csv_rows, write_bytes, write_csv, write_json
from star_evrp.prompt10_runner import ARCHIVE, BASELINES, MIN, MODES, NAS, NPP, PROD, PROD_NPP, load_config, specs
from star_evrp.statistics import wilson_lower


COHORTS = {"e1dev":(24,12,570,1742),"e1":(96,48,2321,6864),"e2":(96,48,2321,6864),
           "e3":(96,48,2321,6864),"sample":(24,12,570,1742),"e4":(96,48,2321,6864),"e5":(24,12,570,1742)}
STRESS = ("nominal","scale125","sigma125","copula035")


def key(r):
    return r["parent"],r["variant"],r["route_id"]


def cell_key(r):
    return r["method"],r["target"],r["profile"],r["samples"],r["condition"],r["repeat"]


def read_stage(out, stage, conf, frozen):
    path = out/"checks"/f"{stage}.json"
    if not path.exists():
        return None, dict(stage=stage,status="missing",rows=0)
    manifest=read_json(path)
    if manifest["status"]!="complete":
        return None,dict(stage=stage,status=manifest["status"],
                         rows=sum(r["rows"] for r in manifest["cases"]),errors=manifest["errors"])
    instances, parents, exposed, fleet = COHORTS[stage]
    cases=manifest["cases"]
    require(len(cases)==instances and sum(c["exposed"] for c in cases)==exposed and
            sum(c["routes"] for c in cases)==fleet and sum(c["no_charge"] for c in cases)==fleet-exposed,
            f"{stage} cohort cardinality")
    require(manifest["source_hashes"]==frozen["source_hashes"], f"{stage} implementation changed")
    matrix=specs(stage,conf)
    expected={(*item,"nominal",None) for item in matrix}
    if stage=="e4":
        expected={(*item,condition,None) for item in matrix for condition in STRESS}
    elif stage=="e5":
        expected={(*item,"nominal",repeat) for item in matrix for repeat in range(conf["timing_repeats"])}
        expected |= {(m,.95,"c64",512,"historical_c64",None) for m in (MIN,NPP)}
    rows, audit, parity = [], [], []
    for item in cases:
        bundle=read_bundle(out/"raw"/stage/(item["case"]+".json.gz"))
        context=bundle["context"]
        require(context["stage"]==stage and context["source_hashes"]==frozen["source_hashes"] and
                context["case"]==item["case"] and context["archive"]==ARCHIVE,"Checkpoint provenance")
        payload=bundle["rows"]
        rr=payload["metrics"]
        require(len(rr)==item["rows"]==item["exposed"]*len(expected) and payload["counts"]["exposed"]==item["exposed"],
                f"{stage} case coverage")
        by_route=grouped(rr,key)
        require(len(by_route)==item["exposed"],"Case routes are missing")
        for k,records in by_route.items():
            require(f"{k[0]}__{k[1]}"==item["case"] and set(map(cell_key,records))==expected,
                    "A route lost or duplicated an experimental cell")
            for r in records:
                v=r["validation"]
                require(r["completeness"]=="complete" and r["plan_sha256"]==sha(canonical(r["plan"])) and
                        v["n"]==10000 and v["reliability"]==v["successes"]/v["n"] and
                        abs(v["wilson95_lower_one_sided"]-wilson_lower(v["successes"],v["n"]))<2e-14 and
                        v["attained"]==(v["wilson95_lower_one_sided"]>=r["target"]), "Saved plan or validation is inconsistent")
                require(r["plan"]["route_id"]==k[2] and r["work"]["scenarios_evaluated"]<=r["limits"]["max_scenario_evals"],
                        "Selected-plan identity or work")
        rows.extend(rr)
        audit.extend(payload["audit"])
        parity.extend(payload["parity"])
    route_keys={key(r) for r in rows}
    require(len(route_keys)==exposed and len({k[0] for k in route_keys})==parents,"Incomplete section")
    return dict(rows=rows,audit=audit,parity=parity,keys=route_keys),dict(stage=stage,status="complete",rows=len(rows),
        instances=instances,parents=parents,exposed=exposed,no_charge=fleet-exposed,workers=manifest["workers"],
        start_utc=manifest["start_utc"],end_utc=manifest["end_utc"])


def avg(rows, f):
    return fmean(map(f,rows))


def draws(r):
    return r["work"]["scenarios_evaluated"]


def wall(r):
    return r["wall_seconds"]*1000


def reliability(r):
    return 100*r["validation"]["reliability"]


def completion(r):
    return r["validation"]["completion"]


def attained(r):
    return r["validation"]["attained"]


def summarize(rows):
    latencies=[wall(r) for r in rows]
    q1,q3,p95=map(float,np.quantile(latencies,(.25,.75,.95)))
    stops=Counter(r["termination"] for r in rows)
    provenance=Counter(r["provenance"] for r in rows)
    point=sum(r["validation"]["reliability"]>=r["target"] for r in rows)
    wilson=sum(map(attained,rows))
    return dict(n=len(rows),parents=len({r["parent"] for r in rows}),mean_R_pct=avg(rows,reliability),
        point_attained=point,wilson_attained=wilson,attainment_gap=point-wilson,mean_full_return=avg(rows,completion),
        mean_trials=avg(rows,lambda r:r["work"]["candidates_evaluated"]),mean_search_draws=avg(rows,draws),
        total_search_draws=sum(map(draws,rows)),mean_wall_ms=fmean(latencies),median_wall_ms=median(latencies),
        q25_wall_ms=q1,q75_wall_ms=q3,p95_wall_ms=p95,wall_guard_hits=stops.get("wall",0),
        candidate_cap_hits=sum(r["work"]["candidates_evaluated"]>=r["limits"]["max_candidate_evals"] for r in rows),
        draw_cap_hits=sum(draws(r)>=r["limits"]["max_scenario_evals"] for r in rows),
        denied_draw_requests=sum(r["denied_draw_requests"] or 0 for r in rows),
        generation_cap_hits=sum(r["work"]["generated"]>=10*r["limits"]["max_candidate_evals"] for r in rows),
        mean_generated=avg(rows,lambda r:r["work"]["generated"]),mean_screen_checks=avg(rows,lambda r:r["work"]["screen_checks"]),
        mean_screen_rejections=avg(rows,lambda r:r["screen_rejections"]),
        mean_prefix_rejections=avg(rows,lambda r:r["prefix_rejections"]),
        mean_generation_ms=1000*avg(rows,lambda r:r["work"]["generation_seconds"]),
        mean_deterministic_ms=1000*avg(rows,lambda r:r["work"]["deterministic_seconds"]),
        mean_simulation_ms=1000*avg(rows,lambda r:r["work"]["simulation_seconds"]),
        mean_screening_ms=1000*avg(rows,lambda r:r["work"]["screening_seconds"]),
        mean_other_ms=avg(rows,lambda r:1000*(r["wall_seconds"]-sum(r["work"][f"{name}_seconds"] for name in (
            "generation","deterministic","simulation","screening")))),
        mean_validation_ms=1000*avg(rows,lambda r:r["validation_seconds"]),
        terminate_counts=" ".join(f"{k}={n}" for k,n in sorted(stops.items())),
        provenance_counts=" ".join(f"{k}={n}" for k,n in sorted(provenance.items())))


def displayed(x):
    if x is None:
        return "NA"
    if isinstance(x,float):
        return f"{x:,.3f}"
    return str(x).replace("|"," / ")


def save_table(out,name,records,view=None):
    if not records:
        return
    path=out/"tables"/name
    write_csv(path.with_suffix(".csv"),records)
    fields=view or list(records[0])
    lines=["| "+" | ".join(fields)+" |","| "+" | ".join("---" for _ in fields)+" |"]
    lines.extend("| "+" | ".join(displayed(r.get(k)) for k in fields)+" |" for r in records)
    write_bytes(path.with_suffix(".md"),("\n".join(lines)+"\n").encode())


def selector(rows,method,**where):
    return [r for r in rows if r["method"]==method and all(r[k]==v for k,v in where.items())]


def effects(a,b,case,parents,*,timing=False,cross_run=False,dimensions="overall",metric_names=None):
    aa=grouped(a,key) if timing else {k:[r] for k,r in indexed(a,key).items()}
    bb=grouped(b,key) if timing else {k:[r] for k,r in indexed(b,key).items()}
    require(set(aa)==set(bb) and aa, f"Paired population differs: {case}")
    mp={"reliability_pp":reliability,"wilson_attainment_pp":lambda r:100*attained(r),
        "full_return":completion,"search_draws":draws,"wall_ms":wall}
    data=[]
    for metric in (metric_names or mp):
        fn=mp[metric]
        diffs=[(k,median(map(fn,aa[k]))-median(map(fn,bb[k]))) for k in sorted(aa)]
        total=[(k[0],d) for k,d in diffs]
        vals=bootstrap(total,parents,seed=312406,replicates=9999)
        data.append(dict(comparison=case,group=dimensions,metric=metric,n=len(diffs),parents=len({k[0] for k,d in diffs}),
                         mean=vals[0],lo95=vals[1],hi95=vals[2],parent_mean=vals[3],parent_lo95=vals[4],parent_hi95=vals[5],
                         higher=sum(d>0 for k,d in diffs),equal=sum(d==0 for k,d in diffs),lower=sum(d<0 for k,d in diffs),
                         effect_population="route medians of repeats" if timing else "matched routes",
                         timing_comparability="distinct study runs" if cross_run else "same study run",
                         conditional_on_simulation=True, inference="exploratory pointwise"))
    ta=Counter((bool(median(map(attained,bb[k]))),bool(median(map(attained,aa[k])))) for k in aa)
    transitions=dict(comparison=case,group=dimensions,n=len(aa),gained=ta[False,True],lost=ta[True,False],
                     both_attain=ta[True,True],neither_attains=ta[False,False])
    return data,transitions


def hist_checks(root,archive):
    old=csv_rows(root/"results/conference/data/inputs/method_summary.csv")
    ablation=csv_rows(root/"results/conference/data/inputs/ablation_summary.csv")
    historical=csv_rows(archive/"results/phase5/data/route_results.csv")
    subset=[r for r in historical if r["partition"]=="holdout" and r["method"] in ("CON","MWR","QBR","STaR","STaR-NPP")]
    groups=grouped(subset,lambda r:r["method"])
    require(len(groups)==5 and {len(v) for v in groups.values()}=={2321},"Historical anchor population")
    for anchor in old:
        group=groups[anchor["method"]]
        for a,b,scale in (("mean_R_pct","R",100),("full_return","completion",1),
                          ("mean_trials","candidates_evaluated",1),("search_draws","scenarios_evaluated",1),("wall_ms","wall_ms",1)):
            require(abs(float(anchor[a])-scale*avg(group,lambda r:float(r[b])))<1e-8,f"Historical anchor drift {a}")
        require(int(anchor["attained"])==sum(r["attained"]=="True" for r in group),"Historical attainment anchor")
    by=lambda name:indexed(groups[name],lambda r:(r["parent"],r["variant"],r["route"]))
    npp,original=by("STaR-NPP"),by("STaR")
    require(npp.keys()==original.keys() and all(all(npp[k][f]==original[k][f] for f in ("successes","R","completion","attained"))
                                               for k in npp),"Historical no-progressive route equality")
    return old,[r for r in ablation if r["method"] in ("STaR","STaR-NPP","STaR-NAS")]


def export(root,archive,in_dir,out):
    conf=load_config(root)
    frozen=read_json(in_dir/"checks/registered_holdout.json")
    raw,coverage={},[]
    for stage in COHORTS:
        value,status=read_stage(in_dir,stage,conf,frozen)
        coverage.append(status)
        if value:
            raw[stage]=value
    old,historical_ablations=hist_checks(root,archive)
    save_table(out,"historical_four_method_comparison",old)
    save_table(out,"historical_screening_and_prefix",historical_ablations)
    save_table(out,"coverage",[{k:v for k,v in r.items() if k!="errors"} for r in coverage])
    if "e1" in raw:
        for stage in ("e2","e3","e4"):
            if stage in raw:
                require(raw[stage]["keys"]==raw["e1"]["keys"],"Holdout keys changed between stages")
    if "e1dev" in raw:
        for stage in ("sample","e5"):
            if stage in raw:
                require(raw[stage]["keys"]==raw["e1dev"]["keys"],"Development keys changed between stages")
    comparisons,transitions,summaries,provenance,strata_rows=[],[],{},{},[]
    stats_fields=["method","target","profile","samples","condition","n","mean_R_pct","point_attained","wilson_attained",
                  "attainment_gap","mean_full_return","mean_trials","mean_search_draws","mean_wall_ms","wall_guard_hits"]
    for stage,value in raw.items():
        rows=value["rows"]
        groups=grouped(rows,lambda r:cell_key(r)[:-1])
        result=[]
        for c,items in sorted(groups.items()):
            result.append(dict(zip(("method","target","profile","samples","condition"),c,strict=True),**summarize(items)))
            for p,n in sorted(Counter(r["provenance"] for r in items).items()):
                provenance.setdefault(stage,[]).append(dict(stage=stage,method=c[0],target=c[1],profile=c[2],
                    samples=c[3],condition=c[4],provenance=p,n=n))
        summaries[stage]=result
        save_table(out,stage+"_summary",result,stats_fields if stage!="e5" else
                   ["method","condition","n","mean_R_pct","wilson_attained","mean_search_draws","mean_wall_ms",
                    "q25_wall_ms","median_wall_ms","q75_wall_ms","p95_wall_ms","wall_guard_hits"])
        parents={r["parent"]:r["family"] for r in rows}
        def add(a,b,label,**settings):
            es,tr=effects(a,b,label,parents,**settings)
            comparisons.extend(es)
            transitions.append(tr)
        if stage in ("e1","e1dev"):
            a,b=(selector(rows,m) for m in (PROD,MIN))
            add(a,b,f"{stage}: PROD - MIN")
            add(selector(rows,NAS),b,f"{stage}: NAS - MIN",cross_run=True,
                metric_names=("reliability_pp","wilson_attainment_pp","full_return","search_draws"))
            if stage=="e1":
                for column,func in (("source_visits",lambda r:min(r["source_visits"],3)),
                                    ("family",lambda r:r["family"]),("variant",lambda r:r["variant"]),
                                    ("family_variant",lambda r:r["family"]+"-"+r["variant"])):
                    mapping=grouped(a,func)
                    for name,rr in sorted(mapping.items()):
                        selected=[r for r in b if func(r)==name]
                        ident=f'{column}={"3+" if column=="source_visits" and name==3 else name}'
                        es,tr=effects(rr,selected,"e1: PROD - MIN",parents,dimensions=ident)
                        strata_rows.extend(es)
                        transitions.append(tr)
        elif stage=="e2":
            for t in conf["targets"]:
                add(selector(rows,PROD,target=t),selector(rows,MIN,target=t),f"e2 {t:g}: PROD - MIN")
            for m in (*BASELINES,*MODES):
                ref=selector(rows,m,target=.95)
                base=indexed(ref,key)
                for t in (.90,.99):
                    selected=selector(rows,m,target=t)
                    if m in ("CON","MWR"):
                        require(all(r["plan_sha256"]==base[key(r)]["plan_sha256"] and
                                    r["validation"]["successes"]==base[key(r)]["validation"]["successes"] for r in selected),
                                "An invariant CON/MWR plan changed")
                    add(selected,ref,f"e2 {m}: {t:g} - .95",cross_run=(m=="QBR"),
                        metric_names=("reliability_pp","wilson_attainment_pp","full_return","search_draws"))
        elif stage=="e3":
            for p in conf["budget_profiles"]:
                add(selector(rows,PROD,profile=p),selector(rows,MIN,profile=p),f"e3 {p}: PROD - MIN",
                    cross_run=(p!="c64"),metric_names=None if p=="c64" else
                    ("reliability_pp","wilson_attainment_pp","full_return","search_draws"))
        elif stage=="sample":
            for n in conf["sample_sizes"]:
                add(selector(rows,PROD,samples=n),selector(rows,MIN,samples=n),f"sample {n}: PROD - MIN")
        elif stage=="e4":
            for c in STRESS:
                add(selector(rows,PROD,condition=c),selector(rows,MIN,condition=c),f"e4 {c}: PROD - MIN",
                    metric_names=("reliability_pp","wilson_attainment_pp","full_return"))
            for m in (*BASELINES,*MODES):
                nominal=selector(rows,m,condition="nominal")
                plans=indexed(nominal,key)
                for c in STRESS[1:]:
                    stress=selector(rows,m,condition=c)
                    require(all(r["plan_sha256"]==plans[key(r)]["plan_sha256"] for r in stress),"Stress reoptimized a plan")
                    add(stress,nominal,f"e4 {m}: {c} - nominal",metric_names=("reliability_pp","wilson_attainment_pp","full_return"))
        elif stage=="e5":
            for aa,bb in ((PROD,MIN),(NPP,MIN),(PROD_NPP,PROD),(PROD_NPP,NPP)):
                add(selector(rows,aa,condition="nominal"),selector(rows,bb,condition="nominal"),f"e5: {aa} - {bb}",timing=True)
    flat_provenance=[item for v in provenance.values() for item in v]
    save_table(out,"provenance",flat_provenance)
    save_table(out,"paired_effects",comparisons,
               ["comparison","group","metric","n","parents","mean","lo95","hi95","higher","equal","lower","timing_comparability"])
    save_table(out,"attainment_transitions",transitions)
    save_table(out,"holdout_strata",strata_rows,["group","metric","n","parents","mean","lo95","hi95","higher","equal","lower"])
    events=raw.get("e1dev",{}).get("audit",[])
    write_csv(out/"tables/diagnostic_rejections.csv",events)
    save_table(out,"diagnostic_rejection_summary",[dict(candidates=len(events),empirical_at_target=sum(e["empirical_attained"] for e in events),
        strict_improvements=sum(e["strict_gain"] for e in events),offline_draws=sum(e["audit_draws"] for e in events))])
    parity={}
    for stage in ("e1dev","e1"):
        checks=raw.get(stage,{}).get("parity",[])
        if checks:
            parity[stage]=dict(n=len(checks),**{k:sum(r[k] for r in checks) for k in (
                "plan_equal","validation_equal","score_equal","counters_equal","fresh_wall","archived_wall")})
            require(len(checks)==len(raw[stage]["keys"]),"Parity record count")
            exceptions=[r for r in checks if not all(r[k] for k in ("plan_equal","validation_equal","score_equal","counters_equal"))]
            save_table(out,stage+"_parity_exceptions",exceptions)
    timing_parity=[]
    if "e5" in raw:
        data=indexed([r for r in raw["e5"]["rows"] if r["condition"]=="nominal"],lambda r:(key(r),r["repeat"],r["method"]))
        for left,right in ((NPP,MIN),(PROD_NPP,PROD)):
            n=matches=unbound=unbound_match=0
            for k,repeat,m in sorted(data):
                if m!=left:
                    continue
                a,b=(data[k,repeat,x] for x in (left,right))
                equal=a["plan"]["stops"]==b["plan"]["stops"] and a["search_score"]==b["search_score"]
                stopped=any(r["termination"]=="wall" or r["denied_draw_requests"] or
                            draws(r)>=r["limits"]["max_scenario_evals"] for r in (a,b))
                n+=1;matches+=equal;unbound+=not stopped;unbound_match+=equal and not stopped
            timing_parity.append(dict(challenger=left,reference=right,pairs=n,plan_score_equal=matches,
                                      nonbinding_pairs=unbound,nonbinding_equal=unbound_match))
        save_table(out,"prefix_fixed_work_parity",timing_parity)
    archive_inventory=[
        dict(experiment="E1",cells="archive MIN parity and NAS diagnostic, both cohorts",description="Phase 3 c64 and Phase 5 development/ablations",
             archive_status="raw metrics + saved plans",action="Fresh MIN and PROD, archived NAS"),
        dict(experiment="E2",cells="0.90 / 0.99 QBR and both STaR modes",description="No matching target cells",
             archive_status="missing",action="Reoptimize; CON and MWR attainment reaggregated"),
        dict(experiment="E2",cells="0.95 comparators",description="Phase 3 c64",archive_status="raw metrics + saved plans",
             action="Reuse CON, MWR, QBR; reuse Prompt 10 E1"),
        dict(experiment="E3",cells="c24, s8192, c64_seed2",description="Phase 3 secondary profiles",
             archive_status="raw MIN metrics + saved plans",action="Reuse MIN; fresh PROD"),
        dict(experiment="E3",cells="128 and 1024 development sample sizes",description="Frozen optimizer used 512 full draws",
             archive_status="missing",action="Run both modes"),
        dict(experiment="E4",cells="stress CON and original STaR",description="Phase 3 c64 stress factor and ordinal shocks",
             archive_status="raw stress summaries + original plans",action="Verify and replay matching archived evidence"),
        dict(experiment="E4",cells="stress MWR, QBR, product",description="No nominal-plan stress archive for these methods",
             archive_status="missing",action="Fixed-plan evaluation only"),
        dict(experiment="E5",cells="historical prefix ablation",description="Phase 5 c64 and current conference ablation summary",
             archive_status="raw metrics + saved plans and published aggregates",action="Retain separate, no cross-run speed inference"),
        dict(experiment="E5",cells="serial repeats",description="Phase 6 cooperative guards use a different cohort and budget",
             archive_status="no matching c64 timing panel",action="Fresh serial development panel"),
    ]
    write_csv(out/"archive_inventory.csv",archive_inventory)
    result=dict(coverage=coverage,summaries=summaries,effects=comparisons,transitions=transitions,
                historical=old,historical_ablations=historical_ablations,parity=parity,timing_parity=timing_parity,
                diagnostic=dict(sampled=len(events),empirical_at_target=sum(e["empirical_attained"] for e in events),
                                strict_improvements=sum(e["strict_gain"] for e in events)),
                complete=all(r["status"]=="complete" for r in coverage))
    write_json(out/"checks/reconciliation.json",result)
    return result
