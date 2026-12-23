# Scenario Creation from Bus Logfiles

### 1. Parsing SOME/IP over Ethernet ASC Files

### Frame Layout (always fixed)

Every Ethernet frame in an ASC file has the same header stack before the SOME/IP content:

```
Ethernet header      : 14 bytes  (dst MAC 6 + src MAC 6 + EtherType 2)
IPv4 header          : 20 bytes  (no options assumed)
UDP header           :  8 bytes
---------------------------------
Total pre-SOME/IP    : 42 bytes

SOME/IP header       :  8 bytes  (ServiceID 2 + MethodID 2 + Length 4)
SOME/IP meta header  :  8 bytes  (RequestID 4 + ProtoVer 1 + IfaceVer 1 + MsgType 1 + RetCode 1)
---------------------------------
Application payload starts at byte 58 from the frame start
                         = byte 16 from the SOME/IP header start
```

### The SOME/IP Length Field

The `Length` field in the SOME/IP header covers **everything after itself** — i.e. the
8-byte meta header plus the application payload. It does **not** include the first 8 bytes
of the SOME/IP header (ServiceID + MethodID + Length itself).

```
next_message_start = current_msg_start + 8 + Length
```

This is the correct way to find the boundary between concatenated messages.

### Multiple Messages Per Frame

It is common for a single Ethernet/UDP frame to carry **multiple SOME/IP messages
concatenated back-to-back**. Always check after parsing the first message:

```python
second_start = msg1_start + 8 + first_length
if second_start + 4 <= len(raw):
    second_method_id = struct.unpack_from('>H', raw, second_start + 2)[0]
```

Do not assume a frame contains only one SOME/IP message.

### Rx/Tx Deduplication

In CANoe ASC files, every transmitted frame appears twice:
- Once as `ETH 1 Rx` (received by the bus)
- Once as `ETH 1 Tx` (echo confirmation)

**Filter to `ETH 1 Rx` lines only** to avoid processing each frame twice.

### Extracting the Hex Payload

ASC Ethernet data lines follow this pattern:

```
<timestamp>  ETH 1 Rx   <byte_count>:<hexdata> Ports:<port> Sim:<n>
```

- The `<byte_count>` before the colon is the total raw frame byte count — useful only
  for sanity checking, not for parsing
- The hex data runs from after the colon to ` Ports:` (exclusive)
- Strip whitespace from the hex string before calling `bytes.fromhex()`

```python
after_rx  = line[line.index('ETH 1 Rx') + len('ETH 1 Rx'):].strip()
hex_str   = after_rx[after_rx.index(':') + 1:]
if ' Ports:' in hex_str:
    hex_str = hex_str[:hex_str.index(' Ports:')]
raw = bytes.fromhex(hex_str.strip())
```

---

## 2. SOME/IP VSA_LINEAR Dynamic Serialization

This is the serialization profile used by AUTOSAR-generated SOME/IP services. The ARXML
description of a service may not make the wire format immediately obvious — verify from
raw hex when in doubt.

### Core Rules

- **Every dynamic array** is preceded by a **4-byte big-endian byte-length** giving the
  total byte size of the array contents (not the element count)
- **Every struct instance** — including individual elements inside an array — is preceded
  by a **4-byte big-endian struct byte-length** giving the byte size of its fields
  (not including the length field itself)
- **The length field does not count itself** — it covers only the bytes that follow it
- **Navigate using length fields, not fixed strides** — this is forward-compatible and
  handles optional/future fields correctly:

```python
# Correct: use length field to advance
lane_fields_start = pos
lane_id = struct.unpack_from('>I', app, pos)[0]; pos += 4
# ... parse fields ...
pos = lane_fields_start + lane_struct_len  # jump to next lane

# Wrong: assume fixed element size
pos += 12  # breaks if fields are added later
```

- All integers are **big-endian** regardless of the host platform
- Even apparently fixed-size leaf structs (e.g. a 3-field XYZ point) carry their own
  4-byte struct length prefix on the wire — the ARXML may show them as fixed but the
  serialized form always includes the prefix

### Typical Nested Structure (example: array of structs with an inner array)

```
[4]  outer struct byte-length       ? covers everything below
[4]  item array byte-length         ? total bytes of all items
  per item:
    [4]  item struct byte-length    ? covers item fields below
    [4]  item ID
    [4]  inner array byte-length    ? total bytes of all inner elements
      per inner element:
        [4]  element struct byte-length   ? always present, even for fixed-size elements
        [4]  field X
        [4]  field Y
        [4]  field Z
```

### Unit Conversions

Unit scaling is defined in the ARXML `COMPU-METHOD`. Always read the ARXML for the
specific service — do not assume a universal scale. For the camera lane services used
to develop this guide:

- Raw value type: `Int32`, big-endian
- Physical unit: metres
- Scale factor: `raw × 0.01` (i.e. raw values are in centimetres)

---

## 3. Converting Sensor Lane Data to .scn Routes

### Snapshot Selection

Sensor data arrives as a time series of frames, each expressing geometry **relative to
the sensor's position at that moment**. Do not attempt to stitch frames together without
a known sensor trajectory — the coordinate origin shifts with each frame.

**Use a single representative snapshot:**

1. Parse all frames
2. Select the frame with the most total detected segments (richest geometric content)
3. Use only that frame's data for route geometry

The route will cover the sensor's field of view at the snapshot moment — typically
40–60 m forward. This is geometrically correct and avoids reconstruction errors.

### Which Data Becomes a Route — Ask the User

Before deciding which detected lanes to convert to routes, **always ask the user** to
confirm the selection. Present what was found and offer a recommendation:

> "The best frame (t=X.Xs) contains N detected lanes:
> - Lane A (centerline): X segments, X=[min..max m], Y=[min..max m]
> - Lane B (left boundary): X segments, ...
> - Lane C (right boundary): X segments, ...
>
> In general, only centerline lanes should become routes — boundary lines are
> informational geometry. Do you want to use [centerline lane(s)] as routes,
> or adjust this selection?"

**Reasoning:** The distinction between centerlines and boundaries is domain knowledge
that varies per dataset and sensor type. Future datasets may contain only boundaries,
or additional semantic lane types. The AI should not silently assume which lanes to use.

### Route Geometry Rules

Once the user has confirmed which lanes to use:

- **Point ordering**: follow the segment array order from the data — sensors typically
  report segments from near (X≈0) to far (X=max). This is the natural direction of travel.
- **Deduplication**: remove consecutive points with identical (X, Y) before writing.
  Near-sensor segments often produce duplicate origin points:

```python
def dedup_segments(segments):
    out = []
    for seg in segments:
        if not out or (seg['x'], seg['y']) != (out[-1]['x'], out[-1]['y']):
            out.append(seg)
    return out
```

- **Minimum 2 points** required per route (XSD constraint)
- **Coordinate system**: use `coordinatesystem="cartesian"` in the `.scn` root element
- **Decimal separator**: comma, not period — `x="28,83"` not `x="28.83"`
- **Route width**: always `3` (fixed per schema)
- **Empty stations block**: `<stations/>` with no children is XSD-valid when no stations
  are needed yet

### .scn Schema Notes for Sensor-Derived Scenarios

- The "exactly one station must have `hostvehicle=True`" rule is a **semantic constraint**
  described in the XSD documentation — it is **not enforced by XSD validation**. A file
  with routes but no stations at all will pass XSD validation.
- `simtimemax` should match the actual sensor recording duration (whole seconds, rounded up)
- For Cartesian scenarios, the coordinate origin is arbitrary — it is simply wherever the
  sensor was at the time of the chosen snapshot

### HostVehicle is Mandatory When Detected Objects Are Present

**If the scenario contains any detected-object station (`hostvehicle="False"`), a HostVehicle
station (`hostvehicle="True"`) is absolutely required. The Scenario Editor will refuse to
create the scenario without one.**

This is not just an XSD rule — it is a hard application-level constraint:

- The HostVehicle defines the ego trajectory that all sensor detections are relative to.
  Without it, CANoe cannot resolve the reference frame for the detected objects.
- A scenario with routes but **no stations at all** is valid (routes serve as road geometry).
- A scenario with **only** a HostVehicle station (no detected objects) is also valid.
- But as soon as any `hostvehicle="False"` station is added, a `hostvehicle="True"` station
  **must** exist somewhere in the scenario.

**When generating a scenario from sensor logfiles that contain detected objects:**

1. Always add a HostVehicle station before adding any detected-object stations.
2. Place the HostVehicle as the **first** `<station>` in its `<stations>` block.
3. The HostVehicle route should represent the ego vehicle trajectory — typically the primary
   lane centerline derived from camera data (e.g. Lane_1001), extended to cover the full
   recording duration.
4. Place the HostVehicle at `offset="0"` (start of its route) unless there is a specific
   reason to offset it.
5. Add the relevant sensor element(s) (radar, camera, lidar) as children of the HostVehicle
   station, not as standalone elements.

---

## 4. Reference: Python Parser Pattern

Minimal Python structure for parsing a SOME/IP ASC file with the VSA_LINEAR profile:

```python
import struct

ETH_IP_UDP   = 42   # bytes before SOME/IP header
SOMEIP_HDR   = 8    # ServiceID(2) + MethodID(2) + Length(4)
SOMEIP_META  = 8    # RequestID(4) + ProtoVer(1) + IfaceVer(1) + MsgType(1) + RetCode(1)
SCALE        = 0.01 # raw int32 (cm) -> metres — verify from ARXML for your service

def get_method_id(raw, msg_start):
    return struct.unpack_from('>H', raw, msg_start + 2)[0]

def get_someip_length(raw, msg_start):
    return struct.unpack_from('>I', raw, msg_start + 4)[0]

def get_app_payload(raw, msg_start):
    return raw[msg_start + SOMEIP_HDR + SOMEIP_META:]

def parse_vsa_linear(app):
    """Parse a VSA_LINEAR array-of-structs payload. Returns list of (id, segments)."""
    items = []
    pos = 4  # skip outer struct length
    arr_bytes = struct.unpack_from('>I', app, pos)[0]; pos += 4
    end = pos + arr_bytes
    while pos < end and pos + 4 <= len(app):
        item_len = struct.unpack_from('>I', app, pos)[0]; pos += 4
        item_start = pos
        item_id = struct.unpack_from('>I', app, pos)[0]; pos += 4
        seg_bytes = struct.unpack_from('>I', app, pos)[0]; pos += 4
        seg_end = pos + seg_bytes
        segs = []
        while pos < seg_end and pos + 4 <= len(app):
            seg_len = struct.unpack_from('>I', app, pos)[0]; pos += 4
            seg_start = pos
            if seg_len >= 12 and pos + 12 <= len(app):
                x = struct.unpack_from('>i', app, pos)[0]; pos += 4
                y = struct.unpack_from('>i', app, pos)[0]; pos += 4
                z = struct.unpack_from('>i', app, pos)[0]; pos += 4
                segs.append((x * SCALE, y * SCALE, z * SCALE))
            pos = seg_start + seg_len  # always advance by length field
        if segs:
            items.append((item_id, segs))
        pos = item_start + item_len    # always advance by length field
    return items

with open('logfile.asc') as f:
    for line in f:
        if 'ETH 1 Rx' not in line:
            continue
        # extract hex, parse raw frame
        after = line[line.index('ETH 1 Rx') + len('ETH 1 Rx'):].strip()
        hex_str = after[after.index(':') + 1:]
        if ' Ports:' in hex_str:
            hex_str = hex_str[:hex_str.index(' Ports:')]
        raw = bytes.fromhex(hex_str.strip())

        msg_start = ETH_IP_UDP
        while msg_start + SOMEIP_HDR <= len(raw):
            method_id = get_method_id(raw, msg_start)
            length    = get_someip_length(raw, msg_start)
            app       = get_app_payload(raw, msg_start)

            if method_id == 0x8001:  # replace with your target MethodID
                items = parse_vsa_linear(app)
                # process items ...

            msg_start += SOMEIP_HDR + length  # advance to next message
```
