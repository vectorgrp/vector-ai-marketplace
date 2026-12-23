# VT7001A check (test unit)

Example test unit that exercises a VT7001/VT7001A **without a load**: module identity, internal supply 5 V on OUT1, switching latency of `Active` with a 1 ms transfer cycle, `Active = short circuit` with the supply at 0 V, and the read-back of write variables.

Verified on a VT7001A. It uses these names from the VT System configuration:

| Name | Meaning |
|---|---|
| `Power` | module |
| `Clamp30`, `Clamp15` | OUT1, OUT2 (`AvgVoltage` and `AvgCurrent` of `Clamp30` must be activated) |
| `Power_SupInt` | internal supply |

Add it in CANoe through *Test Setup for Test Units* (`VT7001.vtestunit.yaml`). It switches real power: with an open output the internal supply drives 5 V, so connect nothing sensitive to OUT1.

## .NET variant

`VT7001Net.*` is the same idea as a C# test unit. It checks the lookup (`GetModule`, `GetChannel`, generic `GetChannel<T>`, `ParentModule`), the exceptions for unknown names and for values that are not activated, `IsAvailable`/`TransferCycle`/`IntegrationTime`, and the internal supply at 5 V. It needs the channel names `Power`, `Power_SupInt`, `Clamp30`, `Clamp15`, and `Clamp15` must **not** have `AvgVoltage` activated (the exception test depends on that).
