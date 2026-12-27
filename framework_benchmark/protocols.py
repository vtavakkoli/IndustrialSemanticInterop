"""Opt-in real protocol clients; deliberately separate from the simulator.
Read-only OPC UA/AAS and explicit messaging to user-supplied test brokers.
"""
import json

async def opcua_read(endpoint, node_id, *, timeout=10, security_string=None):
    from asyncua import Client
    client = Client(endpoint, timeout=timeout)
    if security_string:
        await client.set_security_string(security_string)
    async with client:
        return await client.get_node(node_id).read_value()

async def opcua_demo(endpoint="opc.tcp://127.0.0.1:4840/interop/"):
    import asyncio
    from asyncua import Server, ua
    server = Server()
    await server.init()
    server.set_endpoint(endpoint)
    server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    idx = await server.register_namespace("urn:industrial-semantic-interop:demo")
    obj = await server.nodes.objects.add_object(idx, "DemoSensor")
    node = await obj.add_variable(idx, "Temperature", 21.5)
    print("Local demo node:", node.nodeid.to_string(), flush=True)
    async with server:
        await asyncio.Event().wait()

async def aas_get(base_url, shell_id, *, submodel_id=None, token=None, timeout=10):
    """Read an AAS v3 shell or submodel by its UTF-8 identifier."""
    import base64
    import httpx
    encode = lambda x: base64.urlsafe_b64encode(x.encode()).decode().rstrip("=")
    route = "/shells/" + encode(shell_id) if submodel_id is None else "/submodels/" + encode(submodel_id)
    headers = {"Authorization": "Bearer " + token} if token else {}
    async with httpx.AsyncClient(timeout=timeout, headers=headers) as client:
        response = await client.get(base_url.rstrip("/") + route)
        response.raise_for_status()
        return response.json()

def mqtt_publish(host, topic, payload, *, port=1883, timeout=10, tls=False, username=None, password=None):
    import paho.mqtt.publish as publish
    publish.single(topic, payload=json.dumps(payload), qos=1, hostname=host, port=port,
        auth={"username":username,"password":password} if username else None,
        tls={} if tls else None, keepalive=max(1,int(timeout)))

def mqtt_read(host, topic, *, port=1883, timeout=10, tls=False):
    import time
    import paho.mqtt.client as mqtt
    messages = []
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if tls: client.tls_set()
    def connected(c, u, flags, reason, properties):
        if not reason.is_failure: c.subscribe(topic, qos=1)
    client.on_connect = connected
    client.on_message = lambda c,u,m: messages.append(json.loads(m.payload))
    client.connect(host, port, keepalive=30)
    try:
        end = time.monotonic() + timeout
        while not messages and time.monotonic() < end:
            client.loop(timeout=min(0.5,max(0,end-time.monotonic())))
        if not messages: raise TimeoutError("No MQTT message received")
        return messages[0]
    finally:
        client.disconnect()

def kafka_publish(bootstrap_servers, topic, payload, *, timeout=10, config=None):
    from confluent_kafka import Producer
    producer = Producer({"bootstrap.servers":bootstrap_servers, **(config or {})})
    errors = []
    def delivered(err, msg):
        if err is not None: errors.append(str(err))
    producer.produce(topic, json.dumps(payload).encode(), on_delivery=delivered)
    if producer.flush(timeout) or errors: raise RuntimeError("Kafka delivery failed: " + str(errors))

def kafka_read(bootstrap_servers, topic, *, group_id, timeout=10, config=None):
    from confluent_kafka import Consumer
    consumer = Consumer({"bootstrap.servers":bootstrap_servers,"group.id":group_id,
        "auto.offset.reset":"earliest","enable.auto.commit":False, **(config or {})})
    try:
        consumer.subscribe([topic])
        msg = consumer.poll(timeout)
        if msg is None: raise TimeoutError("No Kafka message received")
        if msg.error(): raise RuntimeError(str(msg.error()))
        return json.loads(msg.value())
    finally:
        consumer.close()
