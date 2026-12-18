---
type: Configuration Rules
title: VLANs
---

- A port joins a VLAN only if `vlans` of its network defines the ID: Deploy ignores any other ID in `vlan.vlans` of the port without a message.
- `ingress-tag-mode` decides how the port treats incoming frames:
  - `untagged-or-single-tagged` adds the tag `ingress-tag` to a frame with no tag or one tag.
  - `untagged` leaves a frame without a tag as it is, but forwards it inside the device as if it had the tag `ingress-tag`. With `ingress-tag: 0` the port shows `ingress-tag-mode: none` when the configuration is read again.
- The Vector Hardware Manager allows VLAN IDs in `vlan.vlans` only on ports of a segment with `type: switch`; Validate and Deploy do not check this.