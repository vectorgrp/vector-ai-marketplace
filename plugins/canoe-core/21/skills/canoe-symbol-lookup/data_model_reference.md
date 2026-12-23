# Data model name shape

`::` separates the namespaces and the object. `.` separates everything below the object.

| Declaration | Row `kind` | `symbolName` |
|---|---|---|
| DO `IDevice dev;` | `distobj` | `Veh::Body::dev` |
| struct member `status.health` | `distobj-member` | `Veh::Body::dev.status.health` |
| DO array `array<IDevice, 4> devArray` | `distobj` | `Veh::Body::devArray[0]` |
| sysvar `int32 plain` | `sysvar` | `Veh::Body::plain` |
| struct sysvar member | `sysvar` | `Veh::Body::sysStruct.health` |