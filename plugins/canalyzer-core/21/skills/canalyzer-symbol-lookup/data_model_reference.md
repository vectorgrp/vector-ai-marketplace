# Data model name shape

`::` separates the namespaces and the object. `.` separates everything below the object.

| Declaration | Row `kind` | `symbolName` |
|---|---|---|
| sysvar `int32 plain` | `sysvar` | `Veh::Body::plain` |
| struct sysvar member | `sysvar` | `Veh::Body::sysStruct.health` |