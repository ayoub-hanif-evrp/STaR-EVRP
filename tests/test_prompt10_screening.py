
"""Numerical and behavioral checks for the optional competitive product screen."""

from itertools import product
from math import log, nextafter
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.special import ndtr

from star_evrp.budget import BudgetConfig, BudgetTracker
from star_evrp.competitive_search import Neighborhood, _score, optimize
from star_evrp.deterministic_simulator import SimulatorConfig, simulate_route_fixed
from star_evrp.prompt10_screening import SCREEN_MARGIN, independent_product_upper
from star_evrp.route_evaluator import RouteEvaluator
from star_evrp.route_validator import validate_repair
from star_evrp.scenario_tapes import generate_z_tape, z_tape_for_route
from star_evrp.timing import RouteTiming, TimingStep
from star_evrp.types import NUM_TOL, Route, RouteStop

from tests.conftest import make_synthetic_instance


@pytest.mark.parametrize("marginals,wanted",[
    ([],1.),([.84],.84),([.8,.9],.72),([1,1],1.),([.2,0,1],0.),
    ([1e-300,1e-300],0.),([float("nan")],None),([float("inf"),.99],None),([-1,.99],None),([1.1],None),
])
def test_product_domains(marginals,wanted):
    actual=independent_product_upper(marginals)
    if wanted is None:
        assert actual is None
    else:
        assert actual==pytest.approx(wanted) and actual<=min(marginals,default=1.)


@pytest.mark.parametrize("threshold",[.90,.95,.99])
def test_floating_boundary(threshold):
    root=threshold**.5
    assert independent_product_upper([root,nextafter(root,0)])>=threshold-SCREEN_MARGIN
    assert independent_product_upper([root,root-4e-12])<threshold-SCREEN_MARGIN


def scalar_evaluate(steps, waits):
    time=0.
    valid=True
    departures=[0.]
    for step in steps:
        time=max(time+step.travel,step.ready)
        if step.slot is not None:
            time+=waits[step.slot]
        valid &= time-step.start_deadline<=NUM_TOL
        time+=step.duration
        valid &= time<=step.end_deadline+NUM_TOL
        departures.append(time)
    return valid,time,SimpleNamespace(stops=[SimpleNamespace(departure_time=x) for x in departures])


def test_caps_include_absorbed_wait_and_cover_monotone_breakpoints():
    inf=float("inf")
    seq=(TimingStep(2,-inf,1,inf,inf,0),TimingStep(1,20,2,24,inf,None),
         TimingStep(2,-inf,3,inf,inf,1),TimingStep(1,-inf,0,inf,37,None))
    t=RouteTiming(seq,np.zeros(2),np.ones(2))
    valid,_,trace=scalar_evaluate(seq,[0.,0.])
    assert valid
    caps=t.isolated_caps(trace)
    for slot in range(2):
        lo,hi=0.,100.
        for _ in range(60):
            mid=(lo+hi)/2
            trial=[0.,0.]
            trial[slot]=mid
            if scalar_evaluate(seq,trial)[0]:
                lo=mid
            else:
                hi=mid
        assert lo<=caps[slot] and caps[slot]-lo<1e-6
    assert caps[0]==pytest.approx(20.) and caps[1]==pytest.approx(9.)


def test_point_mass_zero_and_unbounded_tolerance():
    inf=float("inf")
    t=RouteTiming((TimingStep(0,-inf,0,inf,inf,0),),np.array([0.]),np.array([0.]))
    _,_,trace=scalar_evaluate(t.steps,[0.])
    assert t.isolated_caps(trace)[0]==inf
    assert independent_product_upper(t.marginal_bounds(trace))==1.
    zero=RouteTiming((TimingStep(0,-inf,0,inf,0,0),),t.mus,t.sigmas)
    assert independent_product_upper(zero.marginal_bounds(trace))==0.
    exact=RouteTiming((TimingStep(0,-inf,0,inf,1,0),),t.mus,t.sigmas)
    assert independent_product_upper(exact.marginal_bounds(trace))==1.


def test_exact_independent_route_and_correlated_counterexample():
    # The first end deadline binds W1. Readiness then resets the clock,
    # making the second deadline exactly a separate restriction on W2.
    inf=float("inf")
    seq=(TimingStep(0,-inf,0,inf,2,0),TimingStep(0,5,0,inf,inf,None),
         TimingStep(0,-inf,0,inf,7,1))
    t=RouteTiming(seq,np.zeros(2),np.ones(2))
    _,_,trace=scalar_evaluate(seq,[0.,0.])
    p=ndtr(log(2.+NUM_TOL))
    bounds=t.marginal_bounds(trace)
    upper=independent_product_upper(bounds)
    assert p*p<=upper<min(bounds)
    assert upper==pytest.approx(p*p,abs=3e-9)
    assert upper<p<=min(bounds)  # Under a perfectly shared shock R=p, rather than p².
    waits=np.array([[.5,.5],[3.,3.],[.5,3.],[3.,.5]])
    result,_=t.evaluate(waits)
    np.testing.assert_array_equal(result,[True,False,False,False])


def fixture():
    instance=make_synthetic_instance(wait_mu=-6, station_ids=[1001,1002])
    physics=SimulatorConfig(50,1)
    route=Route(route_id=9,stops=[RouteStop(i,energy_charged=0 if i>1000 else None)
                                  for i in (0,1001,1,1001,2,0)])
    return instance,physics,route


def test_ordinal_repeated_slots_and_bounds():
    instance,cfg,route=fixture()
    trace=simulate_route_fixed(instance,route,cfg)
    timing=RouteTiming.from_trace(instance,trace,cfg)
    assert timing.mus.size==2 and timing.mus[0]==timing.mus[1]
    tape=z_tape_for_route(42,instance,route,"opt",128)
    unexpanded=generate_z_tape(42,instance.parent_key,"A",9,"opt",32,1)
    np.testing.assert_array_equal(tape[:32,:1],unexpanded)
    np.testing.assert_array_equal(tape,z_tape_for_route(42,instance,route,"opt",128))
    assert not np.array_equal(tape[:,0],tape[:,1])
    assert not np.array_equal(tape,z_tape_for_route(43,instance,route,"holdout",128))
    for fields in (("OTHER","A",9),("SYNTH_MINI","B",9),("SYNTH_MINI","A",10)):
        assert not np.array_equal(tape,generate_z_tape(42,*fields,"opt",128,2))
    assert np.all(timing.waits(tape)>0)
    assert independent_product_upper(timing.marginal_bounds(trace))==1.


def test_independence_guard_and_original_parity():
    instance,cfg,route=fixture()
    budget=BudgetConfig(wall_seconds=20,max_candidate_evals=30,max_scenario_evals=131072)
    args=(instance,cfg,route,"STaR",budget)
    options=dict(seed=42,samples=512)
    with pytest.raises(ValueError,match="independent"):
        optimize(*args,**options,screening="product",independent_waits=False)
    original=optimize(*args,**options)
    minimum=optimize(*args,**options,screening="min",independent_waits=False)
    product_mode=optimize(*args,**options,screening="product",independent_waits=True)
    for candidate in (minimum, product_mode):
        assert original.route==candidate.route and original.score==candidate.score
        assert original.moves==candidate.moves
        for key in ("candidates_evaluated","scenarios_evaluated","generated","cache_hits","screen_checks"):
            assert original.budget[key]==candidate.budget[key]
        validate_repair(instance,route,candidate.route,cfg)


@pytest.mark.parametrize("samples",[128,512,1024])
def test_prefix_and_full_nonbinding(samples):
    instance,cfg,route=fixture()
    budget=BudgetConfig(wall_seconds=20,max_candidate_evals=45,max_scenario_evals=131072)
    for mode in ("min","product"):
        options=dict(seed=42,samples=samples,screening=mode,independent_waits=True)
        a=optimize(instance,cfg,route,"STaR",budget,**options)
        b=optimize(instance,cfg,route,"STaR",budget,**options,progressive=False)
        assert a.route==b.route and a.score==b.score and a.moves==b.moves
        assert a.budget["scenarios_evaluated"]<=b.budget["scenarios_evaluated"]
        assert a.budget["deterministic_checks"]==a.budget["candidates_evaluated"]<=45


@pytest.mark.parametrize("target,k,successes",tuple(product((.90,.95,.99),(32,128),(0,31,666,1024))))
def test_prefix_optimism_success_and_completion(target,k,successes):
    n=1024
    zero=107.3
    wins=np.arange(n)<successes
    times=np.where(np.arange(n)%3,zero,zero+24.5)
    upper=(int(wins[:k].sum())+n-k)/n
    lower=(times[:k].sum()+(n-k)*zero)/n-1e-8
    s=_score(None,float(wins.mean()),float(times.mean()),target)
    optimistic=_score(None,upper,lower,target)
    assert upper>=wins.mean() and lower<=times.mean() and optimistic>=s
    for incumbent in (s,_score(None,target,zero-1,target),_score(None,1,zero+5,target)):
        assert optimistic>incumbent or s<=incumbent


def test_duplicate_and_generation_budget(monkeypatch):
    instance,cfg,route=fixture()
    def repeat(self, current, entry, **kwargs):
        while True:
            yield "same", current
    monkeypatch.setattr(Neighborhood,"proposals",repeat)
    budget=BudgetConfig(wall_seconds=30,max_candidate_evals=2,max_scenario_evals=4096)
    result=optimize(instance,cfg,route,"STaR",budget,seed=1,samples=512)
    assert result.termination=="generation_cap"
    assert result.budget["generated"]==result.budget["cache_hits"]==20
    assert result.budget["candidates_evaluated"]==1
    assert result.budget["scenarios_evaluated"]==512


def test_deterministic_rejection_and_no_work_for_external_evaluation():
    instance,cfg,route=fixture()
    work=BudgetConfig(wall_seconds=30,max_candidate_evals=3,max_scenario_evals=512)
    tracker=BudgetTracker(work)
    evaluator=RouteEvaluator(instance,cfg,22,"opt",tracker)
    invalid=Route(route_id=9,stops=[RouteStop(0),RouteStop(1001,energy_charged=1000),RouteStop(1),RouteStop(2),RouteStop(0)])
    bad=evaluator.prepare(invalid)
    assert not bad.trace.feasible and not evaluator.extend(invalid,bad,32)
    valid=evaluator.prepare(route)
    assert evaluator.extend(route,valid,512) and not evaluator.extend(route,valid,513)
    assert tracker.candidates_evaluated==2 and tracker.scenarios_evaluated==512
    offline=RouteEvaluator(instance,cfg,23,"holdout")
    assert offline.evaluate_stochastic(route,1000).scenarios==1000
    assert tracker.scenarios_evaluated==512


def test_wall_guard_returns_incumbent_without_admitting_late_proposal(monkeypatch):
    instance,cfg,route=fixture()
    monkeypatch.setattr(BudgetTracker,"elapsed",
                        lambda tracker: tracker.config.wall_seconds if tracker.generated else 0.)
    budget=BudgetConfig(wall_seconds=5,max_candidate_evals=5,max_scenario_evals=4096)
    result=optimize(instance,cfg,route,"STaR",budget,seed=1,samples=512)
    assert result.route==route and result.termination=="wall"
    assert result.budget["generated"]==result.budget["candidates_evaluated"]==1
    assert result.budget["scenarios_evaluated"]==512
