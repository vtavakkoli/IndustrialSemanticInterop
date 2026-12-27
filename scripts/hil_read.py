"""Read-only OPC UA measurement harness; operator supplies approved test endpoint."""
import argparse, asyncio, json, statistics, time
from datetime import datetime, timezone
from framework_benchmark.protocols import opcua_read

async def run(args):
    samples, errors = [], []
    for _ in range(args.samples):
        start = time.perf_counter()
        try:
            await opcua_read(args.endpoint, args.node, security_string=args.security_string)
            samples.append((time.perf_counter()-start)*1000)
        except Exception as exc:
            errors.append(type(exc).__name__)
        await asyncio.sleep(args.interval)
    report = dict(mode="observed_opcua_connection_and_read", timestamp=datetime.now(timezone.utc).isoformat(),
        device_label=args.device_label, requested=args.samples, success=len(samples), errors=errors,
        latency_ms=samples, mean_ms=statistics.mean(samples) if samples else None)
    print(json.dumps(report, indent=2))
    if errors: raise SystemExit(1)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--endpoint",required=True); p.add_argument("--node",required=True)
    p.add_argument("--device-label",required=True); p.add_argument("--samples",type=int,default=10)
    p.add_argument("--interval",type=float,default=1); p.add_argument("--security-string")
    a=p.parse_args()
    if not 1 <= a.samples <= 1000 or a.interval < 0.1: p.error("Invalid sample count or interval")
    asyncio.run(run(a))
