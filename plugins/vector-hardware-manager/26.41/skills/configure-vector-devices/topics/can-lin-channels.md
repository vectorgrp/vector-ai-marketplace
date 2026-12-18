---
type: Configuration Rules
title: CAN and LIN Channels
---

- A named channel missing from `can-channels` is not free: look for it under the other `-channels` sections first.
- A CAN or LIN channel that goes into `can-` or `lin-channels` without a bitrate from the user: ask first whether it keeps the default bitrate or takes a value of the user's.
- `fd-` values in `can-channels` take effect only with `can-protocol: canfd`: with `can20` Deploy drops them without a message.
- In an AUTOSAR file a CAN FD cluster has its data bitrate in `CAN-FD-BAUDRATE`, apart from `BAUDRATE`: read the whole cluster.
