# v1.0 protocol integrations and validation
Install from the repository: `pip install -e '.[api,protocols,test]'`.
Start the local simulation API: `uvicorn framework_benchmark.api:app --host 127.0.0.1`; open http://127.0.0.1:8000/docs.
Build the static explorer: `python -m scripts.build_demo`, then `python -m http.server 8001 --directory docs` and open http://127.0.0.1:8001/demo/.
The browser uses precomputed simulator output, not live protocol results.

## Real protocol clients
All endpoints must be explicitly supplied by the operator. Test only on approved isolated infrastructure.
```python
import asyncio
from framework_benchmark.protocols import opcua_demo, opcua_read, aas_get, mqtt_publish, mqtt_read, kafka_publish, kafka_read
# Run in a separate terminal: asyncio.run(opcua_demo())
# Read a node ID printed by the server:
# asyncio.run(opcua_read("opc.tcp://127.0.0.1:4840/interop/", "ns=2;i=2"))
# AAS v3 read:
# asyncio.run(aas_get("http://127.0.0.1:8081", "urn:example:shell"))
# mqtt_publish("localhost", "interop/demo", {"temperature": 21.5})
# mqtt_read("localhost", "interop/demo")
# kafka_publish("localhost:9092", "interop-demo", {"temperature": 21.5})
# kafka_read("localhost:9092", "interop-demo", group_id="interop-test")
```
The OPC UA demonstration is intentionally unsecured and loopback-only by default. For external servers configure certificates and approved security settings. AAS bearer tokens are optional; use HTTPS in real environments. Use TLS and broker-specific authentication for MQTT/Kafka deployments. These clients are not certification implementations or automatic strategy execution paths.

## Hardware-in-the-loop protocol
Use a dedicated read-only test node, documented device/firmware, network and security configuration. Run:
```sh
python -m scripts.hil_read --endpoint opc.tcp://127.0.0.1:4840/interop/ --node 'ns=2;i=2' --device-label lab-test --samples 20 > observed.json
```
Each sample measures connection plus read. Record hardware, network, protocol security and configuration, repeat with fixed conditions, retain failures, compare against independently measured baselines. Do not mix observed and simulated results. No physical HIL result is claimed.

## Publishing
Configure GitHub Pages source to GitHub Actions, then run Pages workflow. For PyPI, register the repository owner vtavakkoli, repository IndustrialSemanticInterop, workflow pypi.yml, environment pypi as a trusted publisher for industrial-semantic-interop and run the workflow manually from main. Set the GitHub social preview using the artwork in docs/assets/social-preview.svg (export to PNG if required). Zenodo archives published releases only if enabled; add the actual DOI badge once verified.
