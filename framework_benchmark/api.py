"""Local simulation API. No device control endpoints."""
from fastapi import FastAPI, HTTPException, Query
from .explore import compare, SCALES, SECURITY, FAULTS, POLICIES
app = FastAPI(title="IndustrialSemanticInterop", version="1.0.0", description="Simulated benchmark comparisons, not physical measurements.")

@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}

@app.get("/options")
def options():
    return dict(scales=SCALES, security=SECURITY, faults=FAULTS, policies=POLICIES)

@app.get("/benchmark")
def benchmark(scale: str="small", security: str="none", fault: str="none", policy: str="balanced",
              repetitions: int=Query(20, ge=1, le=200), seed: int=4242):
    try:
        return compare(scale, security, fault, policy, repetitions, seed)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
