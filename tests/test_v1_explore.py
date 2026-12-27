import pytest
from framework_benchmark.explore import compare

def test_comparison():
    a=compare(repetitions=3)
    assert a==compare(repetitions=3)
    assert a["mode"]=="simulation" and len(a["rows"])==5
    assert all(0<=r["success_rate"]<=1 and r["latency_ms"]>0 for r in a["rows"])

def test_invalid():
    with pytest.raises(ValueError): compare(scale="invalid")
    with pytest.raises(ValueError): compare(repetitions=201)

def test_api():
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from framework_benchmark.api import app
    c=TestClient(app)
    assert c.get("/health").json()["version"]=="1.0.0"
    assert c.get("/benchmark").json()["mode"]=="simulation"
    assert c.get("/benchmark?repetitions=201").status_code==422
