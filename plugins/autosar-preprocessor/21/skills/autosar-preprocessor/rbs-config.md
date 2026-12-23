# RBS Config Reference

> **ONLY the exact YAML keys shown below are valid. Only write keys the task needs.** Service names, VLAN IDs and IP addresses come from `get_open_rbs_counterparts`, all other values from the user — never invent them.

Pass the file as `rbs_config_file` (with `generate_rbs: true`), never in `custom_patches`. Missing keys mean default behavior. `generate_preprocessor_config` validates the file. Relative paths resolve against its directory.

## Simulation nodes

`simulation-node-configuration` — list of nodes, each with a unique `node-name` and at least one of:

| Key | Entry | Source |
|---|---|---|
| `include-counterpart-of-provided-services` | `provided-service` (node gets the consumer) | `OpenProvidedServices[].ServiceName` |
| `include-counterpart-of-required-services` | `required-service` (node gets the provider) | `OpenRequiredServices[].ServiceName` |
| `include-pdus-from-ips` | IP address (signal-based) | `OpenIpAddresses` |

Use the returned values exactly and assign each to one node at most; everything else stays on `VectorSimulationNode`. Add `vlan-id` only to tell apart services with the same name on different VLANs.

Optional per service: `ip-address`, `udp-port`, `tcp-port`, `counterpart-service-name`, and for required services `someip-provided-event-groups`. Optional per node: `mac-address`.

```yaml
version: '1.0'
simulation-node-configuration:
  - node-name: SimNode_A
    include-counterpart-of-provided-services:
      - provided-service: AddProvider
        vlan-id: 49
        ip-address: 192.168.1.1
        udp-port: 30501
  - node-name: SimNode_B
    include-counterpart-of-required-services:
      - required-service: BrakeConsumer
    include-pdus-from-ips:
      - 10.49.8.234
```

## Advanced parameters (only on request)

```yaml
ethernet-communication-connectors:
  maximum-transmission-unit: 1500          # bytes
someip-provided-event-groups:
  multicast-threshold: 1                   # 0 unicast only, 1 multicast from the 1st client, 2 from the 2nd
  ipv-4-multicast-ip-address: 239.1.1.1    # Adaptive only (or `ipv-6-multicast-ip-address`)
  event-multicast-udp-port: 30490          # Adaptive only
someip-sd-server-service-instance-config:
  offer-cyclic-delay: 1.0                  # seconds
  request-response-delay: {min-value: 0.01, max-value: 0.05}   # seconds
someip-sd-client-event-group-timing-config:
  time-to-live: 3                          # seconds, integer
  subscribe-eventgroup-retry-delay: 1.0    # seconds, requires retry-max > 0
  subscribe-eventgroup-retry-max: 3        # 0 no retry, 255 until acknowledged
default-node-config-path: nodes.yaml       # writes the node config of this run
```

On Adaptive, multicast threshold, address and port only take effect together.
