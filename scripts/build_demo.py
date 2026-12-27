"""Generate static dashboard data from the actual simulation engine."""
import json
from itertools import product
from pathlib import Path
from framework_benchmark.explore import compare,SCALES,SECURITY,FAULTS,POLICIES

def main():
    output=Path("docs/demo/data.json")
    output.parent.mkdir(parents=True,exist_ok=True)
    data={"|".join(s):compare(*s) for s in product(SCALES,SECURITY,FAULTS,POLICIES)}
    output.write_text(json.dumps(data,separators=(",",":")),encoding="utf-8")
if __name__=="__main__": main()
