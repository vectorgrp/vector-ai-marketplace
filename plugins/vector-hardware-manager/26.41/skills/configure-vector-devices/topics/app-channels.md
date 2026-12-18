---
type: Configuration Rules
title: Application Channels
---

- Change `app-channels` only for a request that names an application such as CANoe; "CAN 1" alone is a channel of the device.
- An Application Channel changes only `app-channels`, not the device it points to; on a Vector device host, the host part still goes along.
- A channel asked for as Application Channel <n> takes index <n> of its bus, also when that index points to another channel now: replace it without asking.
- Name in the answer each Application Channel that pointed to another channel before, as old → new.
- A list of mappings, e.g. from a file, changes only the Application Channels it names: one it leaves out stays, and the answer names it.
- In `app-channels` an application's `name` stands in the same list item (`-`) as its `bus-groups`, before them or, from an older Vector Hardware Service, after them: CANoe's `bus-groups` are those in the item with `name: CANoe`.
- Take an application's old mappings from its item in `current.yaml`, not from memory: search for its `name`, e.g. `name: CANoe`, with your search tool and read that item with your file tool, before you write `deploy.yaml` and again before you answer.
