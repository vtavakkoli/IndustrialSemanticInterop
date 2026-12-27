"""Bounded, reusable simulation interface for the API and static dashboard."""
from statistics import mean
from .runner import run_campaign
from .scenarios.definitions import SCENARIO_FLAGS

STRATEGIES = ["direct_translation", "ontology_based", "soa", "opcua_mediated", "adaptive_selection"]
POLICIES = ["balanced", "latency_first", "semantics_first", "security_first", "fault_resilient", "adaptive_auto"]
SCALES = ["small", "medium", "large"]
SECURITY = ["none", "auth", "encryption", "full"]
FAULTS = ["none", *SCENARIO_FLAGS]

def compare(scale="small", security="none", fault="none", policy="balanced", repetitions=20, seed=4242):
    if any(v not in choices for v, choices in [(scale,SCALES),(security,SECURITY),(fault,FAULTS),(policy,POLICIES)]):
        raise ValueError("Unsupported scenario option")
    if not 1 <= repetitions <= 200:
        raise ValueError("Repetitions must be between 1 and 200")
    records = run_campaign(dict(seed=seed, repetitions=repetitions, strategies=STRATEGIES,
        policies=[policy], scales=[scale], security_modes=[security], scenario_flags=[fault]))
    rows = []
    for strategy in STRATEGIES:
        group = [r for r in records if r["strategy"] == strategy]
        rows.append(dict(strategy=strategy, latency_ms=mean(r["latency"] for r in group),
            throughput=mean(r["throughput"] for r in group), success_rate=mean(float(r["success"]) for r in group),
            semantic_rate=mean(float(r["semantic_resolution"]) for r in group),
            fallback_rate=mean(float(r["fallback_used"]) for r in group)))
    return dict(mode="simulation", scale=scale, security=security, fault=fault, policy=policy,
        repetitions=repetitions, seed=seed, rows=rows)
