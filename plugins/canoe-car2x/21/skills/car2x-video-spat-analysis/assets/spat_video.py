"""
spat_video.py - checks whether the traffic lights in an intersection video switch when the
SPAT messages recorded at the same time say they do.

Inputs per recording: the .blf (V2X log), the decoded SPAT CSV of that .blf
(SpatExtractor.can / SpatExtractorUsCn.can replayed in CANoe), the .avi and its .VideoSync
(written by CANoe next to the video).
Regions: EU (ETSI SPATEM over GeoNetworking), US (SAE J2735) and CN (CSAE 53/157); the CSV
says which (column region, missing = EU).

Commands
    pairs      <blf dir> <video dir>
        Which .blf belongs to which video. Never guessed: CANoe stamps the same measurement
        uuid into the .blf and the .VideoSync; in addition the recording times in both file
        headers must overlap. Split measurements (_T001, _T002 ... with one uuid) are paired
        by measurement time. Status per .blf: PROVEN / UNCERTAIN / AMBIGUOUS / ERROR.
    find-lamps <video.avi> <out dir>
        Writes <video>_max.png: brightest value of every pixel over the video, with numbered
        candidates (pixels that switch strongly). Look at it, then write the lamp file.
    check-lamps <video.avi> <lamps.json> <out dir>
        Measures the lamps and checks the lamp file without SPAT: colour, order, red+green
        never together, positions. Writes <video>_lamps.png (labelled lamps). Exit 1 on ERROR.
    frame      <video.avi> <time s> <out.png> [--around X Y]
        Saves the video frame at a measurement time from the report (e.g. to check whether a
        vehicle hides the signal). --around crops 160x120 px around X,Y and zooms 4x.
    analyze    --blf B --spat S --video V --lamps L --out DIR [--max-delay-ms N]
               [--assign HEAD=INTERSECTION:SG] [--explained [HEAD:]FROM[-TO]=TEXT]
               [--finding [HEAD:]FROM[-TO]=TEXT] [--pair-confirmed] [--lamps-confirmed]
        Measures the lamps, compares with SPAT, writes DIR/<blf>_vs_<video>.txt and .json.
        Aborts if .blf and video are not proven to be one measurement. The last report line
        is STATUS: OK / NOT OK / MEASUREMENTS ONLY / OPEN. OPEN lists what the user must
        decide; --assign / --explained / --finding / --*-confirmed record his answers and
        must only be used with what the user actually said.

Lamp file (JSON, one per camera position), coordinates in video pixels:
    {"_search": 6,                         max px the positions may be corrected (0 = exact)
     "kfz_red": [x, y, r], "kfz_amber": [x, y, r], "kfz_green": [x, y, r],
     "ped_red": [x, y, r], "ped_green": [x, y, r],
     "turn_amber": [x, y, r],              any other name: measured, blinking is reported
     "kfz2_red": [x, y, r, search] ...,   2nd head; optional 4th value = own search radius
     "_not_lamps": [[x, y, "reason"]]}    strong find-lamps candidates that are no signal
    The 5 strongest find-lamps candidates (#0..#4) must each be a lamp or be listed in
    _not_lamps; check-lamps / analyze report ERROR otherwise.
    r = half size of the measured square (lamp radius, 1..5). Keep _search below half the
    distance between two lamps, otherwise the correction may jump to the neighbouring lamp.

Requires: Python 3.9+, numpy, opencv-python. No FFmpeg needed.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import struct
import sys
import zlib
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

# =============================================================================================
# BLF reading
#   python-can only reads CAN; these files hold WLAN frames (type 93) and video sync markers
#   (type 108). Two traps: objects are padded by `size % 4` bytes (NOT rounded up to 4), and
#   objects span LOG_CONTAINER boundaries, so all containers are decompressed into one stream
#   before walking it - parsing containers one by one silently loses ~94 % of the objects.
# =============================================================================================
_HDR = struct.Struct("<4sLBBBBBBBBQQLL")
_OBJ = struct.Struct("<4sHHLL")
LOG_CONTAINER, APP_TEXT, WLAN_FRAME, VIDEO_SYNC = 10, 65, 93, 108


def _walk(buf: bytes, pos: int = 0):
    while pos + 16 <= len(buf):
        sig, hsize, _ver, size, otype = _OBJ.unpack_from(buf, pos)
        if sig != b"LOBJ" or size < 16 or pos + size > len(buf):
            return
        ts = struct.unpack_from("<Q", buf, pos + 24)[0] if hsize >= 32 else 0
        yield otype, hsize, ts, buf[pos:pos + size]
        pos += size + size % 4


def blf_objects(path: Path):
    data = path.read_bytes()
    if data[:4] != b"LOGG":
        sys.exit(f"{path} is not a BLF file")
    stream = bytearray()
    for otype, hsize, _ts, blob in _walk(data, _HDR.unpack_from(data, 0)[1]):
        if otype == LOG_CONTAINER:
            method = struct.unpack_from("<H", blob, hsize)[0]
            stream += zlib.decompress(blob[hsize + 16:]) if method == 2 else blob[hsize + 16:]
        else:
            stream += blob
    yield from _walk(bytes(stream))


def blf_header_times(path: Path):
    """(measurement start, last object) from the BLF file header as datetime (clock of the
    recording PC), None where not set."""
    with path.open("rb") as fh:
        d = fh.read(72)
    out = []
    for off in (40, 56):
        y, mo, _dow, day, h, mi, s, ms = struct.unpack_from("<8H", d, off)
        try:
            out.append(datetime(y, mo, day, h, mi, s, ms * 1000))
        except ValueError:
            out.append(None)
    return tuple(out)


def scan(path: Path):
    """One pass over a .blf / .VideoSync: measurement uuid, SPAT frames [(ts, station,
    direct)], video sync times (s), header start/end."""
    uuid, spat, sync, wlan = None, [], [], []
    for otype, h, ts, blob in blf_objects(path):
        if otype == APP_TEXT and uuid is None:
            m = re.search(rb'measurement uuid="([^"]+)"', blob[h + 16:])
            if m:
                uuid = m.group(1).decode()
        elif otype == WLAN_FRAME:
            wlan.append((ts, bytes(blob[h + 22:h + 26])))
            p = _spat_frame(blob[h:])
            if p is not None:
                spat.append((ts, *p))
        elif otype == VIDEO_SYNC:
            sync.append(ts)
    start, end = blf_header_times(path)
    ts_all = [w[0] for w in wlan] or sync
    return {"path": path, "uuid": uuid, "spat": sorted(spat), "start": start, "end": end,
            "sync": np.array(sync, dtype=np.int64) / 1e9, "wlan": wlan,
            "span": (min(ts_all) / 1e9, max(ts_all) / 1e9) if ts_all else None}


def _fmt_span(s):
    return f"{s['start']:%d.%m.%Y %H:%M:%S}-{s['end']:%H:%M:%S}" if s["start"] and s["end"] else "?"


def check_pair(b, v):
    """-> (proven, reasons). Proven = same measurement uuid AND overlapping header times."""
    why = []
    if not b["uuid"] or not v["uuid"]:
        why.append(f"measurement uuid missing in {'the .blf' if not b['uuid'] else 'the .VideoSync'}")
    elif b["uuid"] != v["uuid"]:
        why.append(f"different measurements (uuid {b['uuid']} / {v['uuid']})")
    if None in (b["start"], b["end"], v["start"], v["end"]):
        why.append("recording time missing in the file header")
    elif (min(b["end"], v["end"]) - max(b["start"], v["start"])).total_seconds() <= 0:
        why.append(f"recording times do not overlap (.blf {_fmt_span(b)}, video {_fmt_span(v)})")
    return not why, why


def video_times(videosync: Path) -> np.ndarray:
    """Measurement time (s) of every frame actually written to the video.

    The recorder drops frames under load (_T001: header 3795 frames, 3557 decodable). The
    payload of a sync record is a slot in the nominal frame grid, not a file position, so
    the n-th decodable frame belongs to the n-th record. Using the slot as frame number
    drifts by the number of dropped frames (~8 s at the end of _T001)."""
    t = scan(videosync)["sync"]
    if not len(t):
        sys.exit(f"no video sync records in {videosync}")
    return t


def sync_file(video: Path) -> Path:
    p = video.with_suffix(".VideoSync")
    if not p.exists():
        sys.exit(f"{p} not found - CANoe writes it next to the video, it is required for timing")
    return p


# =============================================================================================
# Which SPAT messages were received DIRECTLY from the intersection's RSU
#   Most SPAT arrive twice: from the RSU and re-broadcast by another device as GeoNetworking
#   forwarder. The copy has a different 802.11 transmitter address than the GN source address
#   and arrives late (measured: ~0.1 s for one intersection, 0.3-0.4 s and up to several
#   seconds for another). Mixed with the direct stream it makes the states flip back and
#   forth around every change and shifts the measured delay. A vehicle's GN layer drops such
#   duplicates; the comparison uses only direct transmissions.
# =============================================================================================
GN_EXT_LEN = {(1, 0): 24, (2, 0): 48, (3, 0): 44, (4, 0): 44, (4, 1): 44,
              (4, 2): 44, (5, 0): 28, (5, 1): 28, (6, 0): 36, (6, 1): 48}   # EN 302 636-4-1


def _gn_common(gn: bytes):
    """GN packet from the basic header -> bytes from the common header on, else None.
    Secured packets (basic header NH = 2, TS 103 097 / IEEE 1609.2 OER) are unwrapped:
    03 81 <hashId> <payload preamble, 0x40 = data> 03 80 <length> <unsecured GN packet>."""
    nh = gn[0] & 0x0F
    if nh == 1:
        return gn[4:]
    if nh != 2:
        return None
    p = gn[4:]
    if len(p) >= 7 and p[:2] == b"\x03\x81" and p[3] & 0x40 and p[4:6] == b"\x03\x80":
        p = p[6:]                                       # signedData
    elif len(p) >= 3 and p[:2] == b"\x03\x80":
        p = p[2:]                                       # unsecuredData
    else:
        return None                                     # encrypted or unknown
    n, p = p[0], p[1:]
    if n & 0x80:                                        # OER long length form
        k = n & 0x7F
        n, p = int.from_bytes(p[:k], "big"), p[k:]
    return p[:n]


def _spat_frame(frame: bytes):
    """-> (stationId, direct) for a SPAT frame (BTP port 2004), else None."""
    i = frame.find(b"\x89\x47")                         # EtherType GeoNetworking
    if i < 0 or len(frame) < i + 6:
        return None
    ch = _gn_common(frame[i + 2:])
    if ch is None or len(ch) < 8:
        return None
    ht, hst = ch[1] >> 4, ch[1] & 0x0F
    ext = GN_EXT_LEN.get((ht, hst))
    if ext is None or len(ch) < 8 + ext + 10 or struct.unpack_from(">H", ch, 8 + ext)[0] != 2004:
        return None
    so = ch[8 + (0 if (ht, hst) in ((1, 0), (5, 0)) else 4):]   # all but beacon/SHB: SN + reserved first
    k = frame[:i].find(b"\xff" * 6)                     # addr1 = broadcast, addr2 follows
    tx = frame[k + 6:k + 12] if k >= 0 else b""
    station = struct.unpack_from(">I", ch, 8 + ext + 4 + 2)[0]   # ITS PDU header after BTP
    return station, tx == so[2:8]


def direct_spat_times(frames, blf: Path, spat_csv: Path):
    """CSV times of directly received messages (+ stations only heard via forwarders), the
    CSV times of the forwarded copies and the replay shift (ns, BLF time - CSV time).
    frames = scan(blf)["spat"].

    The CSV and the .blf are joined in ORDER (one CSV time per SPAT frame): the replay shifts
    times by up to ~1.5 ms, so nearest-time matching confuses two stations sending together.
    The replay may also start its clock at the first bus frame (CN sample log: all SPAT 2 s
    early) - that constant shift is measured here and corrected by the caller."""
    with spat_csv.open(encoding="utf-8") as fh:
        times = sorted({int(r["time_ns"]) for r in csv.DictReader(fh, delimiter=";")})
    if len(times) != len(frames):
        sys.exit(f"ABORT: {len(times)} SPAT messages in {spat_csv.name}, but {len(frames)} in {blf.name} - "
                 f"the CSV does not belong to this .blf or the extraction was incomplete")
    if not times:
        return set(), set(), [], 0
    off = np.array([f[0] for f in frames], dtype=np.int64) - np.array(times, dtype=np.int64)
    shift = int(np.median(off))
    if np.abs(off - shift).max() > SHIFT_TOL_NS:
        sys.exit(f"ABORT: times in {spat_csv.name} do not match {blf.name} (deviation up to "
                 f"{np.abs(off - shift).max() / 1e6:.1f} ms) - the CSV does not belong to this .blf")
    has_direct = defaultdict(bool)
    for _ts, station, direct in frames:
        has_direct[station] |= direct
    keep = {t for t, (_ts, s, d) in zip(times, frames) if d or not has_direct[s]}
    forwarded = {t for t, (_ts, _s, d) in zip(times, frames) if not d}
    only_fwd = sorted(s for s, d in has_direct.items() if not d)
    return keep, forwarded, only_fwd, shift


# =============================================================================================
# US / CN: no GeoNetworking, no forwarding, and the transport header (WSMP PSID / DSMP AID)
#   does not identify SPAT reliably - the CN logs carry SPAT and MAP with the same AID 111.
#   So the .blf is not parsed for SPAT. Instead every CSV message must coincide with a
#   received frame of the .blf after one constant replay shift; that proves the CSV belongs to
#   the .blf. Frames with the transport header of the matched ones bound the recording: the
#   CSV must cover it, otherwise the extraction stopped early.
# =============================================================================================
SHIFT_TOL_NS = 3_000_000


def matched_spat_times(wlan, blf: Path, spat_csv: Path):
    """-> (CSV times, shift ns, problems) for US/CN. wlan = scan(blf)["wlan"]."""
    with spat_csv.open(encoding="utf-8") as fh:
        times = np.array(sorted({int(r["time_ns"]) for r in csv.DictReader(fh, delimiter=";")}), dtype=np.int64)
    if not len(times):
        return set(), 0, []
    ts = np.array(sorted({w[0] for w in wlan}), dtype=np.int64)
    if len(ts) < 2:
        sys.exit(f"ABORT: {blf.name} contains no V2X radio frames - the CSV does not belong to this .blf")
    votes = defaultdict(int)
    for t in times[:: max(1, len(times) // 300)]:
        lo, hi = np.searchsorted(ts, t - 10_000_000_000), np.searchsorted(ts, t + 10_000_000_000)
        for d in set(((ts[lo:hi] - t) // 200_000).tolist()):
            votes[d] += 1
    shift = max(votes.items(), key=lambda kv: kv[1])[0] * 200_000 + 100_000 if votes else 0
    idx = np.clip(np.searchsorted(ts, times + shift), 1, len(ts) - 1)
    near = np.where(np.abs(ts[idx] - times - shift) < np.abs(ts[idx - 1] - times - shift), idx, idx - 1)
    d = ts[near] - times
    shift = int(np.median(d))
    bad = int((np.abs(d - shift) > SHIFT_TOL_NS).sum())
    if bad:
        sys.exit(f"ABORT: {bad} of {len(times)} SPAT messages in {spat_csv.name} have no radio frame in "
                 f"{blf.name} - the CSV does not belong to this .blf")
    key = {}
    for t, k in wlan:
        key.setdefault(t, k)
    keys = defaultdict(int)
    for i in near.tolist():
        keys[key[int(ts[i])]] += 1
    main = max(keys.items(), key=lambda kv: kv[1])[0]
    same = np.array(sorted(t for t, k in wlan if k == main), dtype=np.int64)
    step = float(np.median(np.diff(times))) if len(times) > 1 else 1e9
    tol = max(5e9, 5 * step)
    problems = []
    if times[0] + shift - same[0] > tol or same[-1] - (times[-1] + shift) > tol:
        problems.append(f"SPAT in the CSV {(times[0] + shift) / 1e9:.1f}..{(times[-1] + shift) / 1e9:.1f} s, "
                        f"radio frames of the same kind in the .blf {same[0] / 1e9:.1f}..{same[-1] / 1e9:.1f} s - "
                        f"extraction probably incomplete")
    return set(times.tolist()), shift, problems


# =============================================================================================
# SPAT phase changes
#   eventState 3 red, 4 red-amber, 5/6 green, 7/8 amber. 5/6 and 7/8 look the same on the
#   lamp and are merged. A state counts once it has been held STABLE_S; the change time is
#   its first sighting. SPAT is sent every 100 ms -> time resolution ~0.1 s.
#   US uses the same enum (J2735 MovementPhaseState). CN sends a LightState (column light),
#   translated by CN_STATE: 4 flashing_green counts as green (the green lamp is still lit,
#   blinking), 8 flashing_yellow -> 9 caution. light -1 = current state not determinable,
#   the row is skipped. US/CN are tested up to the phase changes with CANoe recordings; a US or
#   CN intersection video was not available, so the lamp comparison is tested with EU videos only.
# =============================================================================================
STABLE_S = 0.5
MERGE = {6: 5, 8: 7}
NAME = {1: "Dark", 3: "Red", 4: "Red-Amber", 5: "Green", 7: "Amber"}
CN_STATE = {0: 0, 1: 1, 2: 2, 3: 3, 4: 5, 5: 5, 6: 6, 7: 7, 8: 9}


def spat_rows(spat_csv: Path):
    """(time_ns, intersection, sg, J2735 eventState) of every usable CSV row, any region."""
    with spat_csv.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if (r.get("region") or "EU") == "CN":
                light = int(r["light"])
                if light < 0:
                    continue
                st = CN_STATE.get(light, light)
            else:
                st = int(r["eventState"])
            yield int(r["time_ns"]), int(r["intersectionId"]), int(r["signalGroup"]), st


def spat_region(spat_csv: Path):
    with spat_csv.open(encoding="utf-8") as fh:
        r = next(csv.DictReader(fh, delimiter=";"), None)
    return (r.get("region") or "EU") if r else "EU"


def spat_phase_changes(spat_csv: Path, keep=None, shift_ns=0):
    seqs = defaultdict(list)
    for t, inter, sg, st in spat_rows(spat_csv):
        if keep is not None and t not in keep:
            continue
        seqs[(inter, sg)].append(((t + shift_ns) / 1e9, MERGE.get(st, st)))
    out = defaultdict(list)
    for key, seq in seqs.items():
        stable = cand = cand_t = None
        for t, st in seq:
            if st != cand:
                cand, cand_t = st, t
            if cand != stable and t - cand_t >= STABLE_S:
                if stable is not None:
                    out[key].append((cand_t, stable, cand))
                stable = cand
    return out


def spat_message_times(spat_csv: Path, keep, shift_ns=0):
    """{(intersection, sg): sorted message times (s)} of the used messages."""
    out = defaultdict(set)
    for t, inter, sg, _st in spat_rows(spat_csv):
        if t in keep:
            out[(inter, sg)].add((t + shift_ns) / 1e9)
    return {k: np.array(sorted(v)) for k, v in out.items()}


def _max_gap(times, lo, hi):
    """Largest gap (s) without a message in [lo, hi]."""
    inner = times[(times >= lo) & (times <= hi)]
    return float(np.diff(np.concatenate(([lo], inner, [hi]))).max())


# =============================================================================================
# Lamp measurement (one pass over the video)
#   1. Position correction: within +-search px the lamp centre is where the brightness varies
#      most over time (sampled every 0.2 s). Positions read off an image are typically
#      2-5 px off, which at 640x480 is the whole lamp.
#   2. Brightness of every frame = mean of the (2r+1)^2 square per colour channel.
# =============================================================================================
SAMPLE_EVERY_S, SKIP_S = 0.2, 1.0
LAMP_NAME = re.compile(r"^(kfz|ped)\d*_(red|amber|green)$")


def load_lamps(path: Path):
    if not path.exists():
        sys.exit(f"{path} not found")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{path}: not valid JSON ({e})")
    default = int(cfg.get("_search", 0))
    lamps, bad = {}, []
    for e in cfg.get("_not_lamps", []):
        if not (isinstance(e, list) and len(e) == 3 and all(isinstance(i, int) for i in e[:2])
                and isinstance(e[2], str) and e[2].strip()):
            bad.append(f"_not_lamps: expected [x, y, \"reason\"], not {e}")
    for k, v in cfg.items():
        if k.startswith("_"):
            continue
        if k.startswith(("kfz", "ped")) and not LAMP_NAME.match(k):
            bad.append(f"{k}: name must be kfz*/ped* + _red/_amber/_green")
        elif not isinstance(v, list) or len(v) not in (3, 4) or not all(isinstance(i, int) for i in v):
            bad.append(f"{k}: expected [x, y, r] or [x, y, r, search] as integers")
        elif not 1 <= v[2] <= 10 or v[0] < 0 or v[1] < 0:
            bad.append(f"{k}: r must be 1..10, x/y >= 0")
        else:
            lamps[k] = (v[0], v[1], v[2], v[3] if len(v) > 3 else default)
    if bad:
        sys.exit(f"{path}: invalid lamp file:\n  " + "\n  ".join(bad))
    if not lamps:
        sys.exit(f"{path}: no lamps defined")
    return lamps


def measure_lamps(video: Path, n_sync: int, lamps: dict):
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        sys.exit(f"cannot open {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    outside = [n for n, (x, y, r, s) in lamps.items() if x - r - s < 0 or y - r - s < 0
               or x + r + s >= W or y + r + s >= H]
    if outside:
        sys.exit(f"lamp(s) {', '.join(outside)} (with search range) outside the image {W}x{H}")
    step, skip = max(1, round(fps * SAMPLE_EVERY_S)), round(fps * SKIP_S)
    win = {}
    for name, (x, y, r, s) in lamps.items():
        m = s + r
        win[name] = (max(0, x - m), max(0, y - m), min(W, x + m + 1), min(H, y + m + 1))
    crops = {n: [] for n in lamps}
    vmax, i = None, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        for name, (x0, y0, x1, y1) in win.items():
            crops[name].append(f[y0:y1, x0:x1].copy())
        if i >= skip and i % step == 0:
            vmax = f.copy() if vmax is None else np.maximum(vmax, f, out=vmax)
        i += 1
    cap.release()
    n_frames = len(next(iter(crops.values())))
    if n_frames == 0:
        sys.exit(f"{video}: no readable frames")

    sample = [i for i in range(n_frames) if i >= skip and i % step == 0]
    refined, brightness, moved = {}, {}, {}
    for name, (x, y, r, s) in lamps.items():
        stack = np.stack(crops[name])
        x0, y0 = win[name][:2]
        nx, ny = x, y
        if s > 0:
            g = stack[sample].astype(np.float32).max(axis=3)
            std = cv2.blur(g.std(axis=0), (2 * r + 1, 2 * r + 1))
            yy, xx = np.mgrid[0:std.shape[0], 0:std.shape[1]]
            inside = (np.abs(xx + x0 - x) <= s) & (np.abs(yy + y0 - y) <= s)
            py, px = np.unravel_index(int(np.argmax(np.where(inside, std, -1))), std.shape)
            nx, ny = int(px + x0), int(py + y0)
        refined[name] = [nx, ny, r]
        moved[name] = (nx - x, ny - y, s > 0 and max(abs(nx - x), abs(ny - y)) == s)
        patch = stack[:n_sync, ny - y0 - r:ny - y0 + r + 1, nx - x0 - r:nx - x0 + r + 1]
        brightness[name] = np.round(patch.reshape(len(patch), -1, 3).mean(axis=1), 1)  # b, g, r
    if vmax is None:
        vmax = np.zeros((H, W, 3), np.uint8)
    return refined, brightness, moved, n_frames, (W, H), vmax


# =============================================================================================
# Lamp on/off
#   * channel with the largest variance (lamps overexpose to white, hue is useless):
#     R for red/amber, B for green (green LEDs are cyan-ish)
#   * two brightness levels by 1-D k-means (Otsu is biased when on/off are unbalanced)
#   * hysteresis at 35 % / 65 % between the levels; 5-frame median against LED PWM flicker
#   * >= 2 on/off cycles shorter than 1.5 s = blinking (turn arrow), reported as one episode
#   * first 0.5 s discarded: auto exposure settles and every lamp looks lit
# =============================================================================================
MEDIAN_WIN, LOW_FRAC, HIGH_FRAC = 5, 0.35, 0.65
MIN_SEPARATION, BLINK_MAX_PERIOD, WARMUP_S = 30.0, 1.5, 0.5


def _kmeans2(v):
    lo, hi = float(np.percentile(v, 1)), float(np.percentile(v, 99))
    for _ in range(50):
        mid = (lo + hi) / 2
        a, b = v[v <= mid], v[v > mid]
        nlo, nhi = (float(a.mean()) if a.size else lo), (float(b.mean()) if b.size else hi)
        if abs(nlo - lo) < 1e-3 and abs(nhi - hi) < 1e-3:
            break
        lo, hi = nlo, nhi
    return lo, hi


def _median(x, win):
    p = np.pad(x, win // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(p, win), axis=-1)


def _binarize(v, off, on):
    lo, hi = off + LOW_FRAC * (on - off), off + HIGH_FRAC * (on - off)
    out = np.empty(len(v), dtype=bool)
    cur = bool(v[0] > (lo + hi) / 2)
    for i, val in enumerate(v):
        if cur and val < lo:
            cur = False
        elif not cur and val > hi:
            cur = True
        out[i] = cur
    return out


def _episodes(t, state):
    edges = [0, *(np.flatnonzero(np.diff(state.astype(np.int8)) != 0) + 1), len(state)]
    runs = [("on" if state[edges[i]] else "off", float(t[edges[i]]), float(t[edges[i + 1] - 1]))
            for i in range(len(edges) - 1)]
    merged, i = [], 0
    while i < len(runs):
        j = i
        while (j + 1 < len(runs) and runs[j + 1][2] - runs[j][1] < BLINK_MAX_PERIOD
               and runs[j][2] - runs[j][1] < BLINK_MAX_PERIOD):
            j += 1
        if j - i >= 3:
            merged.append(("blinking", runs[i][1], runs[j][2]))
        else:
            merged.extend(runs[i:j + 1])
        i = j + 1
    return merged


def lamp_signals(t, brightness):
    """-> times after warm-up, {lamp: (on/off array, colour of the switched light) or None
    if it does not switch}, info lines"""
    keep = t - t[0] >= WARMUP_S
    tk = t[keep]
    sig, info = {}, []
    for lamp, bgr in brightness.items():
        bgr = bgr[keep]
        ch = int(np.argmax(bgr.std(axis=0)))
        v = _median(bgr[:, ch], MEDIAN_WIN)
        off, on = _kmeans2(v)
        if on - off < MIN_SEPARATION:
            info.append(f"   {lamp:<11} does not switch visibly (bright/dark only {on - off:.0f} apart)")
            sig[lamp] = None
            continue
        st = _binarize(v, off, on)
        diff = bgr[st].mean(axis=0) - bgr[~st].mean(axis=0) if st.any() and (~st).any() else None
        sig[lamp] = (st, diff)
    return tk, sig, info


def lamp_colour(diff):
    """Colour of the light a lamp adds when on (mean on-frame minus mean off-frame, b g r).
    The centre overexposes to white, but the difference keeps the hue: green LEDs add almost
    no red, red and amber add red as the strongest channel. Red vs amber is NOT separable
    this way (measured overlap) - geometry and timing decide that."""
    if diff is None:
        return "?"
    b, g, r = diff
    if max(b, g, r) < MIN_SEPARATION / 2:
        return "?"
    if r < 0.6 * max(b, g):
        return "green"
    if r >= 0.85 * max(b, g):
        return "red/amber"
    return "?"


# =============================================================================================
# Lamp file plausibility (no SPAT needed)
#   ERROR = impossible for a correct lamp file (light has the wrong colour, red and green of
#           one head on together, two names on one spot, position at the search edge)
#           -> the analysis stays OPEN until the file is fixed or the user confirms it.
#   NOTE  = unusual but possible (lamp never switches, horizontal head, very long amber).
# =============================================================================================
BOTH_ON_MAX, DARK_MAX, AMBER_MAX_S = 0.03, 0.10, 6.0
LAMP_BGR = {"red": (0, 0, 255), "amber": (0, 200, 255), "green": (0, 255, 0)}


def head_lamps(names):
    heads = defaultdict(dict)
    for name in names:
        m = LAMP_NAME.match(name)
        if m:
            heads[name.rsplit("_", 1)[0]][m.group(2)] = name
    return heads


def check_lamps(refined, moved, sig, eps):
    issues = []
    for name, (dx, dy, edge) in moved.items():
        if edge:
            issues.append(("NOTE", f"{name}: position at the edge of the search range ({dx:+d},{dy:+d}) px - check "
                                    f"in the image whether the circle sits on the lamp"))
    names = list(refined)
    for i, n1 in enumerate(names):
        for n2 in names[i + 1:]:
            (x1, y1, r1), (x2, y2, r2) = refined[n1], refined[n2]
            if max(abs(x1 - x2), abs(y1 - y2)) <= r1 + r2:
                issues.append(("ERROR", f"{n1} and {n2} measure the same spot ({x1},{y1}) - "
                                         f"search range too large or position wrong"))
    for prefix, cols in sorted(head_lamps(names).items()):
        base = "kfz" if prefix.startswith("kfz") else "ped"
        need = ("red", "amber", "green") if base == "kfz" else ("red", "green")
        miss = [c for c in need if c not in cols]
        if miss:
            issues.append(("NOTE", f"{prefix}: no {', '.join(miss)} lamp given - its changes are missing in the comparison"))
        if base == "ped" and "amber" in cols:
            issues.append(("NOTE", f"{cols['amber']}: pedestrian signal with amber? Not compared"))
        st = {}
        for c, name in cols.items():
            s = sig.get(name)
            if s is None:
                issues.append(("NOTE", f"{name} does not switch visibly in the video - check the position"))
                continue
            st[c] = s[0]
            got, want = lamp_colour(s[1]), ("green" if c == "green" else "red/amber")
            if got == "?":
                issues.append(("NOTE", f"{name}: light colour not clearly measurable"))
            elif got != want:
                issues.append(("ERROR", f"{name}: the light at this spot is {got}, not "
                                         f"{c} - name or position wrong"))
        order = [c for c in need if c in cols]
        if len(order) >= 2:
            xs, ys = [refined[cols[c]][0] for c in order], [refined[cols[c]][1] for c in order]
            if not all(y2 > y1 for y1, y2 in zip(ys, ys[1:])):
                flat = max(xs) - min(xs) > max(ys) - min(ys)
                issues.append(("NOTE" if flat else "ERROR",
                               f"{prefix}: lamps not in the order {'-'.join(order)} from top "
                               f"to bottom" + (" (horizontal signal head?)" if flat else " - names swapped?")))
        for c1, c2 in (("red", "green"), ("amber", "green")):
            if c1 in st and c2 in st:
                both = float((st[c1] & st[c2]).mean())
                if both > BOTH_ON_MAX:
                    issues.append(("ERROR", f"{prefix}: {c1} and {c2} on together {both:.0%} of the time - "
                                             f"lamps do not belong to one signal head or position wrong"))
        if all(c in st for c in need):
            dark = float((~np.logical_or.reduce([st[c] for c in need])).mean())
            if dark > DARK_MAX:
                issues.append(("NOTE", f"{prefix}: all lamps dark {dark:.0%} of the time (hidden? signal off?)"))
        if base == "kfz" and "amber" in cols:
            long = [e - s for state, s, e in eps.get(cols["amber"], []) if state == "on" and e - s > AMBER_MAX_S]
            if long:
                issues.append(("NOTE", f"{cols['amber']}: {len(long)}x on longer than {AMBER_MAX_S:.0f} s "
                                        f"(up to {max(long):.0f} s) - really amber?"))
    return issues


def check_candidates(video: Path, lamps_path: Path, dirs, refined):
    """The strongest find-lamps candidates must be a lamp in the file or be listed in
    _not_lamps with a reason - so that no signal head is silently left out."""
    cf = next((d / f"{video.stem}_candidates.json" for d in dirs
               if (d / f"{video.stem}_candidates.json").exists()), None)
    data = json.loads(cf.read_text(encoding="utf-8")) if cf else None
    if not data or data.get("size") != video.stat().st_size:
        return [("ERROR", f"no find-lamps candidate list for {video.name} in the output folder - "
                          f"run find-lamps, otherwise it is not checked whether a signal head is missing")]
    cfg = json.loads(lamps_path.read_text(encoding="utf-8"))
    search = int(cfg.get("_search", 0))
    excluded = [(x, y, why) for x, y, why in cfg.get("_not_lamps", [])]
    issues = [("NOTE", f"candidate ({x},{y}) is no signal according to the lamp file: {why}") for x, y, why in excluded]
    for c in data["candidates"][:CAND_TOP]:
        near = any(max(abs(c["x"] - x), abs(c["y"] - y)) <= r + search + 3 for x, y, r in refined.values())
        if not near and not any(max(abs(c["x"] - x), abs(c["y"] - y)) <= 5 for x, y, _ in excluded):
            issues.append(("ERROR", f"candidate #{c['nr']} ({c['x']},{c['y']}, {c['colour']}, variation "
                                     f"{c['variation']:.0f}) is not assigned to a lamp - check in the image: signal "
                                     f"-> add it; no signal -> add to _not_lamps with reason; unsure -> ask the user"))
    return issues


def lamp_table(refined, moved, sig):
    L = []
    for name, (x, y, r) in refined.items():
        dx, dy, _ = moved[name]
        s = sig.get(name)
        what = ("does not switch" if s is None else
                f"on {s[0].mean():4.0%} of the time, light {lamp_colour(s[1])}")
        L.append(f"   {name:<11} x={x:<4} y={y:<4} r={r}  corrected ({dx:+d},{dy:+d})  {what}")
    return L


def _label(img, text, org, colour=(255, 255, 255), scale=0.5):
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, colour, 1, cv2.LINE_AA)


def _head_box(refined, names, pad, W, H):
    xs, ys = [refined[n][0] for n in names], [refined[n][1] for n in names]
    return max(0, min(xs) - pad), max(0, min(ys) - pad), min(W, max(xs) + pad + 1), min(H, max(ys) + pad + 1)


def _zoom(img, box, height):
    x0, y0, x1, y1 = box
    z = height / (y1 - y0)
    return cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST), z


def _stack(rows, gap=6):
    width = max(r.shape[1] for r in rows)
    return np.vstack([cv2.copyMakeBorder(r, 0, gap, 0, width - r.shape[1], cv2.BORDER_CONSTANT) for r in rows])


def render_lamps(img, refined, path):
    """Max image with every lamp circled + a zoomed, labelled tile per signal head - the
    picture the user confirms the lamp file with."""
    H, W = img.shape[:2]
    sc = max(1, round(1280 / W))
    big = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
    groups = defaultdict(list)
    for name in refined:
        groups[name.rsplit("_", 1)[0]].append(name)
    tiles = []
    for prefix, names in groups.items():
        for n in names:
            x, y, r = refined[n]
            cv2.circle(big, (x * sc, y * sc), (r + 4) * sc, LAMP_BGR.get(n.rsplit("_", 1)[-1], (255, 255, 255)), 1)
        bx0, by0, bx1, _ = _head_box(refined, names, 6, W, H)
        _label(big, prefix, (bx1 * sc + 4, by0 * sc + 12))
        box = _head_box(refined, names, 25, W, H)
        tile, z = _zoom(img, box, 300)
        tile = cv2.copyMakeBorder(tile, 24, 0, 0, 120, cv2.BORDER_CONSTANT)
        for n in names:
            x, y, r = refined[n]
            c = LAMP_BGR.get(n.rsplit("_", 1)[-1], (255, 255, 255))
            cy = int((y - box[1] + 0.5) * z) + 24
            cv2.circle(tile, (int((x - box[0] + 0.5) * z), cy), int((r + 1) * z), c, 1)
            _label(tile, n, (tile.shape[1] - 116, cy + 5), c, 0.45)
        _label(tile, prefix, (4, 17))
        tiles.append(cv2.copyMakeBorder(tile, 0, 0, 0, 8, cv2.BORDER_CONSTANT))
    rows, row = [big], []
    for tile in tiles:
        if row and sum(t.shape[1] for t in row) + tile.shape[1] > big.shape[1]:
            rows.append(_stack_h(row))
            row = []
        row.append(tile)
    if row:
        rows.append(_stack_h(row))
    cv2.imwrite(str(path), _stack(rows))


def _stack_h(tiles):
    h = max(t.shape[0] for t in tiles)
    return np.hstack([cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, 0, cv2.BORDER_CONSTANT) for t in tiles])


def render_events(video, t, items, refined, path, limit=12):
    """items: [(time, head prefix, text)]. One row per burst of changes of one head: the head
    1 s before, at the first change, at the last change and 1 s after - evidence for the user
    (vehicle in front of the signal? lamp really switched?)."""
    clusters = []
    for tt, prefix, text in sorted(items, key=lambda i: (i[1], i[0])):
        c = clusters[-1] if clusters else None
        if c and c["head"] == prefix and tt - c["t1"] <= 1.5:
            c["t1"] = tt
            c["text"].append(text)
        else:
            clusters.append({"head": prefix, "t0": tt, "t1": tt, "text": [text]})
    clusters = sorted(clusters, key=lambda c: c["t0"])[:limit]
    idx = lambda x: int(min(np.searchsorted(t, x), len(t) - 1))
    want = {}
    for c in clusters:
        c["times"] = sorted({c["t0"] - 1.0, c["t0"], c["t1"], c["t1"] + 1.0})
        for x in c["times"]:
            want[idx(x)] = None
    cap, i = cv2.VideoCapture(str(video)), 0
    while i <= max(want):
        ok, f = cap.read()
        if not ok:
            break
        if i in want:
            want[i] = f
        i += 1
    cap.release()
    rows = []
    for c in clusters:
        frames = [(x, want.get(idx(x))) for x in c["times"]]
        frames = [(x, f) for x, f in frames if f is not None]
        if not frames:
            continue
        H, W = frames[0][1].shape[:2]
        box = _head_box(refined, [n for n in refined if n.rsplit("_", 1)[0] == c["head"]], 40, W, H)
        tiles = []
        for x, f in frames:
            tile, _ = _zoom(f, box, 200)
            tile = cv2.copyMakeBorder(tile, 22, 0, 0, 6, cv2.BORDER_CONSTANT)
            _label(tile, f"{t[idx(x)]:.2f} s", (4, 16))
            tiles.append(tile)
        row = _stack_h(tiles)
        head = np.zeros((26, max(row.shape[1], 900), 3), np.uint8)
        _label(head, f"{head_label(c['head'])} {c['t0']:.2f}-{c['t1']:.2f} s: {'; '.join(c['text'])}"[:130], (4, 18))
        rows.append(_stack([head, row], gap=0))
    if rows:
        cv2.imwrite(str(path), _stack(rows, gap=10))


# =============================================================================================
# Comparison
#   Each signal head (kfz*, ped*) is assigned the ONE signal group that explains most of its
#   lamp changes with the most constant delay. Matching is semantic: "green on" may only pair
#   with a SPAT change TO green, within +-MATCH_WINDOW_S. Nearest-change matching without that
#   rule produced contradictory assignments.
#   delay = t_video - t_spat; positive = lamp switched after SPAT announced it.
#
#   The assignment counts as CERTAIN only if it explains >= MIN_EVENTS changes, >= 90 % of the
#   checkable ones, beats the next different candidate by >= 2 changes (and 20 %), and the
#   delays spread less than 1 s. Otherwise the user must name the signal group (--assign).
#   Lamp changes without a SPAT match are classified, never silently dropped:
#     EDGE         SPAT of the signal group starts/ends within the match window - not checkable
#     GAP          > GAP_MAX_S without SPAT of the signal group around the change - not checkable
#     USER         the user explained it (--explained, e.g. vehicle in front of the signal)
#     FINDING      the user confirmed it as a real mismatch (--finding) -> status NOT OK
#     UNEXPLAINED  everything else -> status OPEN, picture for the user
#   A head set with --assign whose changes are all EDGE / GAP / USER is not checked -> status OPEN.
# =============================================================================================
MATCH_WINDOW_S = 2.0
MIN_EVENTS, MIN_EXPLAINED, GAP_MAX_S = 4, 0.9, 1.0
HEADS = {
    "kfz": {"amber on": {(3, 4), (5, 7)}, "red off": {(4, 5), (3, 5)}, "green on": {(4, 5), (3, 5)},
            "amber off": {(4, 5), (7, 3)}, "green off": {(5, 7), (5, 3)}, "red on": {(7, 3), (5, 3)}},
    "ped": {"red off": {(3, 5), (4, 5)}, "green on": {(3, 5), (4, 5)},
            "green off": {(5, 3), (5, 7)}, "red on": {(5, 3), (7, 3)}},
}


def head_events(eps, t_first):
    """{head prefix: {event: [times]}}, blink episodes. Changes before the warm-up are ignored."""
    heads, blink = defaultdict(lambda: defaultdict(list)), []
    for lamp, runs in eps.items():
        prefix, colour = lamp.rsplit("_", 1) if "_" in lamp else (lamp, "")
        base = "kfz" if prefix.startswith("kfz") else "ped" if prefix.startswith("ped") else None
        for st, a, b in runs:
            if st == "blinking":
                blink.append((lamp, a, b))
            elif base and a > t_first + WARMUP_S + 0.1 and f"{colour} {st}" in HEADS[base]:
                heads[prefix][f"{colour} {st}"].append(a)
    return heads, blink


def _nearest(changes, t, allowed):
    best = None
    for ts, a, b in changes:
        if (a, b) in allowed and abs(t - ts) <= MATCH_WINDOW_S and (best is None or abs(t - ts) < abs(t - best[0])):
            best = (ts, a, b)
    return best


def assign(events, rules, spat, t_lo, t_hi):
    ranked = []
    for key, changes in spat.items():
        changes = [c for c in changes if t_lo - MATCH_WINDOW_S <= c[0] <= t_hi + MATCH_WINDOW_S]
        matched = [(ev, t, m) for ev, ts in events.items() for t in ts
                   if (m := _nearest(changes, t, rules[ev]))]
        if matched:
            d = [t - m[0] for _, t, m in matched]
            ranked.append((len(matched), -float(np.std(d)), key, matched))
    ranked.sort(key=lambda r: (r[0], r[1]), reverse=True)
    return ranked


def head_label(prefix):
    base = "kfz" if prefix.startswith("kfz") else "ped"
    return ("Vehicle signal" if base == "kfz" else "Pedestrian signal") + prefix[len(base):]


def forward_lag(spat_csv, keep, forwarded, shift_ns=0):
    """Per intersection: how much later the forwarded copies announce the same phase change."""
    d = spat_phase_changes(spat_csv, keep - forwarded, shift_ns)
    f = spat_phase_changes(spat_csv, forwarded, shift_ns)
    lag = defaultdict(list)
    for key, changes in d.items():
        for t, a, b in changes:
            m = [ft - t for ft, fa, fb in f.get(key, []) if (fa, fb) == (a, b) and -2 <= ft - t <= 5]
            if m:
                lag[key[0]].append(min(m, key=abs) * 1000)
    return lag


def _parse_assign(values, known):
    out = {}
    for v in values or []:
        m = re.fullmatch(r"\s*(\w+)\s*=\s*(\d+)\s*:\s*(\d+)\s*", v)
        if not m:
            sys.exit(f"--assign {v!r}: expected HEAD=INTERSECTION:SG, e.g. kfz=8215:1")
        if m.group(1) not in known:
            sys.exit(f"--assign {v!r}: signal head {m.group(1)} is not in the lamp file ({', '.join(known)})")
        out[m.group(1)] = (int(m.group(2)), int(m.group(3)))
    return out


def _parse_explained(values):
    out = []
    for v in values or []:
        m = re.fullmatch(r"\s*(?:([A-Za-z]\w*)\s*:)?\s*(\d+(?:\.\d+)?)\s*(?:-\s*(\d+(?:\.\d+)?))?\s*=\s*(.+)", v)
        if not m:
            sys.exit(f"--explained {v!r}: expected [HEAD:]FROM[-TO]=TEXT, e.g. ped:41.0-43.5=truck hides the signal")
        lo, hi = float(m.group(2)), float(m.group(3) or m.group(2))
        out.append((m.group(1), lo - 0.15, hi + 0.15, m.group(4).strip(), v))
    return out


def _f(x):
    return None if x is None else round(float(x), 3)


def analyze(a):
    blf, spat_csv, video, out = Path(a.blf), Path(a.spat), Path(a.video), Path(a.out)
    for p in (blf, spat_csv, video, Path(a.lamps)):
        if not p.exists():
            sys.exit(f"{p} not found")
    out.mkdir(parents=True, exist_ok=True)
    b, v = scan(blf), scan(sync_file(video))
    pair_ok, pair_why = check_pair(b, v)
    if not pair_ok and not a.pair_confirmed:
        sys.exit(f"ABORT: {blf.name} and {video.name} are not proven to be the same measurement:\n  - "
                 + "\n  - ".join(pair_why)
                 + "\nAsk the user. Only if he explicitly confirms the pairing: --pair-confirmed")
    region = spat_region(spat_csv)
    if region == "EU" and not b["spat"]:
        sys.exit(f"ABORT: no ETSI SPAT messages (GeoNetworking, BTP port 2004) in {blf.name}, but the CSV "
                 f"{spat_csv.name} is an EU extraction - clarify region or file with the user.")
    if region != "EU" and b["spat"]:
        sys.exit(f"ABORT: {blf.name} contains ETSI SPAT (EU), but the CSV {spat_csv.name} is a "
                 f"{region} extraction - clarify the region with the user, extract again for EU.")
    t = v["sync"]
    if not len(t):
        sys.exit(f"ABORT: no timestamps in {sync_file(video).name}")
    lamps = load_lamps(Path(a.lamps))
    known_heads = sorted(head_lamps(lamps))
    forced = _parse_assign(a.assign, known_heads)
    expl = [(*x, "USER") for x in _parse_explained(a.explained)] + \
           [(*x, "FINDING") for x in _parse_explained(a.finding)]

    if region == "EU":
        keep, forwarded, only_fwd, shift = direct_spat_times(b["spat"], blf, spat_csv)
        extract_problems = []
    else:
        keep, shift, extract_problems = matched_spat_times(b["wlan"], blf, spat_csv)
        forwarded, only_fwd = set(), []
    if not keep:
        sys.exit(f"ABORT: {spat_csv.name} contains no SPAT messages")
    spat = spat_phase_changes(spat_csv, keep, shift)
    msgs = spat_message_times(spat_csv, keep, shift)
    in_video = sorted(k for k, x in msgs.items() if ((x >= t[0]) & (x <= t[-1])).any())
    for head, key in forced.items():
        if key not in in_video:
            sys.exit(f"ABORT: --assign {head}={key[0]}:{key[1]}: this signal group sent no SPAT during the video "
                     f"({t[0]:.1f}..{t[-1]:.1f} s). Signal groups with SPAT in this time: "
                     + ", ".join(f"{i}:{s}" for i, s in in_video) + " - check the value with the user")
    sp_lo, sp_hi = (min(keep) + shift) / 1e9, (max(keep) + shift) / 1e9
    if min(sp_hi, t[-1]) - max(sp_lo, t[0]) <= 0:
        sys.exit(f"ABORT: SPAT ({sp_lo:.1f}..{sp_hi:.1f} s) and video ({t[0]:.1f}..{t[-1]:.1f} s) "
                 f"do not overlap in time")

    refined, brightness, moved, n_frames, (W, H), vmax = measure_lamps(video, len(t), lamps)
    n_sync = len(t)
    n = min(n_sync, n_frames)
    t = t[:n]
    brightness = {k: x[:n] for k, x in brightness.items()}
    tk, sig, _info = lamp_signals(t, brightness)
    eps = {lamp: _episodes(tk, s[0]) for lamp, s in sig.items() if s}
    issues = check_lamps(refined, moved, sig, eps) + \
        check_candidates(video, Path(a.lamps), [out, Path(a.lamps).parent], refined)
    heads, blink = head_events(eps, t[0])
    t_lo, t_hi = float(t[0]), float(t[-1])
    gaps = np.diff(t)

    stem = f"{blf.stem}_vs_{video.stem}"
    lamps_png = out / f"{video.stem}_lamps.png"
    render_lamps(vmax, refined, lamps_png)
    (out / f"{video.stem}_lamps.json").write_text(json.dumps(refined, indent=1), encoding="utf-8")

    open_points, notes = [], []
    if not pair_ok:
        notes.append("pairing .blf/video NOT technically provable (" + "; ".join(pair_why)
                     + "), confirmed by the user (--pair-confirmed)")
    if n_frames != n_sync:
        open_points.append(f"[User] video has {n_frames} readable frames, the .VideoSync {n_sync} timestamps - "
                           f"the time of each frame cannot be determined reliably")
    lamp_err = [s for lvl, s in issues if lvl == "ERROR"]
    if lamp_err and a.lamps_confirmed:
        notes.append(f"lamp check reports {len(lamp_err)} ERROR, the user nevertheless confirmed the lamps in "
                     f"the image {lamps_png.name} (--lamps-confirmed)")
    elif lamp_err:
        open_points.append(f"[Agent] lamp check: {len(lamp_err)} ERROR - fix the lamp file (image "
                           f"{lamps_png.name}). If that fails: show the image to the user and ask")
    notes += [s for lvl, s in issues if lvl == "NOTE"]

    pair_line = (f"PROVEN - same measurement uuid {b['uuid']}, recording .blf {_fmt_span(b)}, video {_fmt_span(v)}"
                 if pair_ok else "NOT PROVEN, confirmed by the user: " + "; ".join(pair_why))
    L = [f"Recording {blf.name}  /  SPAT {spat_csv.name}",
         f"Video     {video.name}  {W}x{H}, {t_lo:.3f} .. {t_hi:.3f} s measurement time",
         f"Pairing   {pair_line}",
         f"Lamps     {Path(a.lamps).name}",
         "Delay = time video - time SPAT  (+ = lamp switches AFTER the SPAT announcement)",
         "",
         "== Video",
         f"   {n_frames} frames readable, {n_sync} timestamps"
         + ("" if n_frames == n_sync else "  -> frame/time assignment UNCERTAIN"),
         f"   frame interval {np.median(gaps) * 1000:.0f} ms, largest gap {gaps.max() * 1000:.0f} ms "
         f"(frames dropped by the recorder)",
         "",
         f"== Lamp check (image: {lamps_png.name})"]
    L += lamp_table(refined, moved, sig)
    L += [f"   {lvl}: {s}" for lvl, s in issues] or ["   no findings"]
    L.append("")
    L.append("== SPAT reception")
    if region == "EU":
        L.append(f"   {len(keep)} messages received directly from the sender used, {len(forwarded)} forwarded "
                 f"copies discarded")
    else:
        L.append(f"   region {region}: {len(keep)} messages used (no forwarding, every message "
                 f"matched to a radio frame of the .blf)")
    if abs(shift) > 1_000_000:
        L.append(f"   replay time offset {shift / 1e6:+.1f} ms relative to the recording measured and corrected")
    for p in extract_problems:
        open_points.append(f"[Agent] {p} - repeat the extraction")
        L.append(f"   ERROR: {p}")
    if only_fwd:
        L.append(f"   stations received ONLY via forwarders (copies used): {', '.join(map(str, only_fwd))}")
    for inter, lags in sorted(forward_lag(spat_csv, keep, forwarded, shift).items()):
        L.append(f"   intersection {inter}: forwarded copies vs. direct reception median "
                 f"{np.median(lags):+.0f} ms (min {min(lags):+.0f}, max {max(lags):+.0f} ms)")
    L.append("")

    rows, results, unexplained, used_expl, n_found = [], [], [], set(), 0
    for prefix in sorted(heads):
        events = heads[prefix]
        rules = HEADS["kfz" if prefix.startswith("kfz") else "ped"]
        total = sum(len(x) for x in events.values())
        name = head_label(prefix)
        user = {}
        for ev, ts_ in events.items():
            for tt in ts_:
                for j, (hd, lo, hi, text, _raw, kind) in enumerate(expl):
                    if (hd is None or hd == prefix) and lo <= tt <= hi:
                        user[(ev, tt)] = (kind, text)
                        used_expl.add(j)
                        break
        ranked = assign({ev: [tt for tt in ts_ if user.get((ev, tt), ("",))[0] != "USER"]
                         for ev, ts_ in events.items()}, rules, spat, t_lo, t_hi)
        if prefix in forced:
            top = next((r for r in ranked if r[2] == forced[prefix]), None) or (0, 0.0, forced[prefix], [])
        elif ranked:
            top = ranked[0]
        else:
            open_points.append(f"[Agent] {name}: no signal group matches the {total} lamp changes - "
                               f"check lamp file and pairing")
            L += [f"== {name}: no signal group matches ({total} lamp changes)", ""]
            continue
        key, matched = top[2], top[3]
        same = [r[2] for r in ranked if r[2] != key and r[0] == top[0] and abs(r[1] - top[1]) < 1e-3]
        others = [r for r in ranked if r[2] != key and r[2] not in same]
        mt = msgs.get(key, np.array([]))
        k_lo, k_hi = (float(mt[0]), float(mt[-1])) if len(mt) else (t_lo, t_lo)
        done = {(ev, tt) for ev, tt, _ in matched}
        evlist = [{"t": _f(tt), "event": ev, "class": "EXPLAINED", "spat_t": _f(ts), "spat_from": NAME.get(fa, fa),
                   "spat_to": NAME.get(fb, fb), "delay_ms": round((tt - ts) * 1000, 3)}
                  for ev, tt, (ts, fa, fb) in matched]
        for ev, ts_ in events.items():
            for tt in ts_:
                if (ev, tt) in done:
                    continue
                if (ev, tt) in user and user[(ev, tt)][0] == "USER":
                    cls, text = "USER", f"explained by the user: {user[(ev, tt)][1]}"
                elif (ev, tt) in user:
                    cls, text = "FINDING", f"FINDING (confirmed by the user): {user[(ev, tt)][1]}"
                elif tt - MATCH_WINDOW_S < k_lo or tt + MATCH_WINDOW_S > k_hi - STABLE_S:
                    cls, text = "EDGE", "not checkable: SPAT of this signal group starts/ends within +-2 s"
                elif (gap := _max_gap(mt, tt - MATCH_WINDOW_S, tt + MATCH_WINDOW_S)) > GAP_MAX_S:
                    cls, text = "GAP", f"not checkable: no SPAT of this signal group received for {gap:.1f} s"
                else:
                    cls, text = "UNEXPLAINED", f"NO matching SPAT change within +-{MATCH_WINDOW_S:.0f} s"
                    unexplained.append((tt, prefix, ev))
                evlist.append({"t": _f(tt), "event": ev, "class": cls, "text": text})
        evlist.sort(key=lambda e: e["t"])
        m = len(matched)
        n_ung = sum(e["class"] in ("UNEXPLAINED", "FINDING") for e in evlist)
        n_found += sum(e["class"] == "FINDING" for e in evlist)
        relevant = m + n_ung
        second = others[0][0] if others else 0
        d = np.array([e["delay_ms"] for e in evlist if e["class"] == "EXPLAINED"], dtype=float)
        crit = []
        if m < MIN_EVENTS:
            crit.append(f"only {m} changes explained (min. {MIN_EVENTS})")
        if relevant and m / relevant < MIN_EXPLAINED:
            crit.append(f"only {m} of {relevant} checkable changes explained")
        if m - second < max(2, 0.2 * m):
            crit.append(f"next candidate intersection {others[0][2][0]} sg {others[0][2][1]} explains {second}"
                        if others else "too few changes for a comparison")
        if len(d) and d.max() - d.min() > 1000:
            crit.append(f"delay spreads by {d.max() - d.min():.0f} ms")
        if prefix in forced:
            basis = "SET BY USER"
            if ranked and ranked[0][2] != key and ranked[0][2] not in same and ranked[0][0] > m:
                notes.append(f"{name}: user setting intersection {key[0]} sg {key[1]} explains {m}/{total}, "
                             f"intersection {ranked[0][2][0]} sg {ranked[0][2][1]} would explain {ranked[0][0]}/{total}")
            if not m and not n_ung:
                why = ", ".join(f"{sum(e['class'] == c for e in evlist)} {c}" for c in ("EDGE", "GAP", "USER")
                                if any(e["class"] == c for e in evlist))
                open_points.append(f"[User] {name}: none of its {total} lamp changes was compared with SPAT ({why}) - "
                                   f"this head is not checked, there is no verdict for it. Tell the user")
        elif crit:
            basis = "UNCERTAIN"
            cands = ", ".join(f"intersection {r[2][0]} sg {r[2][1]} ({r[0]})" for r in ranked[:3])
            open_points.append(f"[User] {name}: signal group not certain ({'; '.join(crit)}). Candidates (explained "
                               f"changes): {cands}. Only use a statement of the user with --assign {prefix}=INTERSECTION:SG")
        else:
            basis = "CERTAIN"
        if same:
            notes.append(f"{name}: " + ", ".join(f"intersection {s[0]} sg {s[1]}" for s in [key, *same])
                         + " switch identically in this video and cannot be told apart (same values)")

        L.append(f"== {name} -> intersection {key[0]}, signal group {key[1]}  [{basis}]"
                 + (f"  (switching identically: {', '.join(f'intersection {s[0]} sg {s[1]}' for s in same)})" if same else ""))
        counts = {c: sum(e["class"] == c for e in evlist) for c in ("EDGE", "GAP", "USER", "FINDING")}
        L.append(f"   {m}/{relevant} checkable lamp changes explained"
                 + "".join(f", {k} {lbl}" for lbl, k in (("not checkable (recording edge)", counts["EDGE"]),
                                                         ("not checkable (SPAT gap)", counts["GAP"]),
                                                         ("explained by the user", counts["USER"]),
                                                         ("FINDING (no SPAT change)", counts["FINDING"])) if k))
        if crit and prefix not in forced:
            L.append(f"   uncertain, because: {'; '.join(crit)}")
        mv = mt[(mt >= t_lo) & (mt <= t_hi)]
        if len(mv):
            L.append(f"   SPAT of this signal group during the video: {len(mv)} messages, largest gap "
                     f"{_max_gap(mt, max(t_lo, k_lo), min(t_hi, k_hi)):.1f} s")
        for r in others[:2]:
            L.append(f"   next candidate: intersection {r[2][0]} sg {r[2][1]}: {r[0]}/{total}")
        L.append("")
        for e in evlist:
            what = f"{name} {e['event']}"
            if e["class"] == "EXPLAINED":
                trans = f"{e['spat_from']} -> {e['spat_to']}"
                res = f"SPAT {e['spat_t']:8.3f} s  {trans:<18} {e['delay_ms']:+5.0f} ms"
            else:
                res = e["text"]
            rows.append((e["t"], what, res))
        results.append({"head": prefix, "name": name, "intersection": key[0], "signal_group": key[1],
                        "same_switching": [list(s) for s in same], "assignment": basis, "assignment_doubts": crit,
                        "explained": m, "checkable": relevant, "changes_total": total,
                        "delay_ms": None if not len(d) else {"median": round(float(np.median(d)), 1),
                                                             "min": round(float(d.min()), 1), "max": round(float(d.max()), 1)},
                        "events": evlist})
    for lamp, s, e in blink:
        rows.append((s, f"{lamp} blinking until {e:.1f} s", "(no SPAT state of its own)"))
    for j, x in enumerate(expl):
        if j not in used_expl:
            notes.append(f"--explained {x[4]!r} matches no lamp change")

    if not results:
        open_points.append("[Agent] no signal heads kfz*/ped* with lamp changes - check the lamp file")
    inters = sorted({r["intersection"] for r in results})
    if len(inters) > 1 and not all(r["head"] in forced for r in results):
        open_points.append(f"[User] signal heads were assigned to different intersections "
                           f"({', '.join(map(str, inters))}) - ask which intersection the camera shows")
    sheet = out / f"{stem}_unexplained.png"
    if sheet.exists():
        sheet.unlink()
    if unexplained:
        render_events(video, t, unexplained, refined, sheet)
        times = ", ".join(f"{x[0]:.1f}" for x in sorted(unexplained)[:12])
        open_points.append(f"[User] {len(unexplained)} lamp changes unexplained (at {times} s) - look at image "
                           f"{sheet.name}, show it to the user and ask (signal hidden? real error?). Record the "
                           f"answer: harmless cause --explained HEAD:FROM-TO=TEXT, real error --finding HEAD:FROM-TO=TEXT")

    L.append("== Timeline")
    for tt, what, res in sorted(rows):
        L.append(f"   {tt:8.3f} s  {what:<34} {res}")
    L.append("")
    L.append("== Result")
    ok = True
    for r in results:
        if not r["delay_ms"]:
            L.append(f"   {r['name']:<18} [{r['assignment']}] no change explained")
            continue
        dm = r["delay_ms"]
        line = (f"   {r['name']:<18} intersection {r['intersection']} sg {r['signal_group']} [{r['assignment']}]  "
                f"{r['explained']}/{r['checkable']} explained, delay median {dm['median']:+.0f} ms "
                f"(min {dm['min']:+.0f}, max {dm['max']:+.0f})")
        if a.max_delay_ms is not None:
            bad = sum(abs(e["delay_ms"]) > a.max_delay_ms for e in r["events"] if e["class"] == "EXPLAINED")
            r["over_limit"] = bad
            ok &= bad == 0
            line += f"  -> {'within' if bad == 0 else f'{bad}x above'} {a.max_delay_ms:.0f} ms"
        L.append(line)
    if open_points:
        status = "OPEN"
    elif n_found:
        status = "NOT OK"
        notes.append(f"{n_found} lamp changes without SPAT change (confirmed by the user as finding)")
    elif a.max_delay_ms is None:
        status = "MEASUREMENTS ONLY"
        notes.append("no limit given (--max-delay-ms) - measurements only, no OK/NOT OK")
    else:
        status = "OK" if ok else "NOT OK"
    if open_points:
        L.append("   Open - clarify first, then analyse again ([Agent] fix it yourself, [User] ask the user):")
        L += [f"     - {s}" for s in open_points]
    if notes:
        L.append("   Notes:")
        L += [f"     - {s}" for s in notes]
    L.append(f"   Accuracy: SPAT every ~100 ms, video {np.median(gaps) * 1000:.0f} ms per frame. The delay "
             f"includes the camera latency (timestamp = arrival of the frame).")
    L.append(f"STATUS: {status}" + (f" (limit {a.max_delay_ms:.0f} ms)" if a.max_delay_ms is not None else ""))

    txt = "\n".join(L)
    report = out / f"{stem}.txt"
    report.write_text(txt, encoding="utf-8")
    summary = {
        "status": status, "open_points": open_points, "notes": notes, "max_delay_ms": a.max_delay_ms,
        "inputs": {"blf": str(blf), "spat_csv": str(spat_csv), "video": str(video), "lamps": str(Path(a.lamps)),
                   "assign": a.assign or [], "explained": a.explained or [], "finding": a.finding or [],
                   "pair_confirmed": bool(a.pair_confirmed), "lamps_confirmed": bool(a.lamps_confirmed)},
        "pairing": {"proven": pair_ok, "uuid_blf": b["uuid"], "uuid_video": v["uuid"], "problems": pair_why},
        "video": {"frames": n_frames, "timestamps": n_sync, "t_start": _f(t_lo), "t_end": _f(t_hi),
                  "frame_ms": round(float(np.median(gaps)) * 1000)},
        "lamp_check": [{"level": lvl, "text": s} for lvl, s in issues], "lamps_measured": refined,
        "heads": results,
        "files": {"report": str(report), "lamps_image": str(lamps_png),
                  "unexplained_image": str(sheet) if unexplained else None},
    }
    (out / f"{stem}.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(txt)
    print(f"\n-> {report}\n-> {out / f'{stem}.json'}\n-> {lamps_png}" + (f"\n-> {sheet}" if unexplained else ""))


# =============================================================================================
# Helper commands
# =============================================================================================
def _overlap_s(b, v):
    if None in (b["start"], b["end"], v["start"], v["end"]):
        return None
    return (min(b["end"], v["end"]) - max(b["start"], v["start"])).total_seconds()


def _span_overlap_s(b, v):
    """Overlap (s) of the object time stamps. Only meaningful within one measurement (same
    uuid): all its split files share the measurement clock."""
    if not b["span"] or not v["span"]:
        return 0.0
    return min(b["span"][1], v["span"][1]) - max(b["span"][0], v["span"][0])


def pairs(a):
    blfs = [scan(p) for p in sorted(Path(a.blf_dir).glob("*.blf"))]
    vids = [scan(p) for p in sorted(Path(a.video_dir).glob("*.VideoSync"))]
    if not blfs:
        sys.exit(f"no .blf in {a.blf_dir}")
    n_uuid = defaultdict(int)
    for b in blfs:
        if b["uuid"]:
            n_uuid[b["uuid"]] += 1
    used = set()
    print(f"{'.blf':<26} {'SPAT':>6}  {'Video':<16} {'Status':<11} Reason")
    for b in blfs:
        same = [v for v in vids if b["uuid"] and v["uuid"] == b["uuid"]]
        split = len(same) > 1 or (same and n_uuid[b["uuid"]] > 1)
        part = split
        if split:
            # split measurement (_T001, _T002 ...): the parts that overlap in measurement time belong
            # together - accepted only if exactly one video and one .blf overlap each other
            hit = [v for v in same if _span_overlap_s(b, v) > 0]
            rivals = [o for o in blfs if o["uuid"] == b["uuid"] and hit and _span_overlap_s(o, hit[0]) > 0]
            if len(hit) == 1 and len(rivals) == 1:
                same, split = hit, False
        if split:
            status, vid, why = "AMBIGUOUS", ", ".join(v["path"].stem for v in same), \
                f"uuid {b['uuid']} in {len(same)} videos / {n_uuid[b['uuid']]} .blf, the measurement time " \
                f"does not pair them one to one"
        elif same:
            v = same[0]
            ok, problems = check_pair(b, v)
            vid = v["path"].with_suffix(".avi").name
            if not v["path"].with_suffix(".avi").exists():
                ok, problems = False, problems + [f"{vid} missing next to the .VideoSync"]
            status = "PROVEN" if ok else "ERROR"
            if not ok:
                why = "; ".join(problems)
            elif part:
                # the header start of every part is the measurement start -> use the measurement clock
                why = (f"same measurement uuid, split measurement: measurement time "
                       f"{b['span'][0]:.0f}-{b['span'][1]:.0f} s overlaps {_span_overlap_s(b, v):.0f} s")
            else:
                why = f"same measurement uuid, recording time {_fmt_span(b)} overlaps {_overlap_s(b, v):.0f} s"
        else:
            near = [v for v in vids if (not b["uuid"] or not v["uuid"]) and (_overlap_s(b, v) or 0) > 0]
            if near:
                status, vid = "UNCERTAIN", ", ".join(v["path"].stem for v in near)
                why = "no common measurement uuid, only the recording time matches"
            else:
                status, vid, why = "no video", "-", f"recording {_fmt_span(b)}"
        used.update(v["path"] for v in same)
        print(f"{b['path'].name:<26} {len(b['spat']):>6}  {vid:<16} {status:<11} {why}")
    for v in vids:
        if v["path"] not in used:
            print(f"{'-':<26} {'':>6}  {v['path'].stem:<16} {'no .blf':<11} recording {_fmt_span(v)}")
    print("\nAnalyse only PROVEN pairs without asking. UNCERTAIN / AMBIGUOUS / ERROR: show to the user "
          "and ask, never guess. SPAT = number of ETSI SPAT messages (EU; 0 for EU: nothing to compare). "
          "US/CN recordings always show 0 here - for them only the SPAT extraction in CANoe counts.")


CAND_TOP = 5


def find_lamps(a):
    """Brightest value per pixel + candidates whose brightness varies most over time. Moving
    traffic and trees also vary, so the candidates are a hint - the max image decides."""
    video, out = Path(a.video), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        sys.exit(f"cannot open {video}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step, skip = max(1, round(fps * SAMPLE_EVERY_S)), round(fps * SKIP_S)
    s = sq = vmax = None
    n = idx = 0
    while cap.grab():
        if idx >= skip and idx % step == 0:
            ok, f = cap.retrieve()
            if ok:
                g = f.astype(np.float32).mean(axis=2)
                if s is None:
                    s, sq, vmax = np.zeros_like(g), np.zeros_like(g), f.copy()
                s += g
                sq += g * g
                np.maximum(vmax, f, out=vmax)
                n += 1
        idx += 1
    cap.release()
    if not n:
        sys.exit(f"{video}: no readable frames after the first {SKIP_S:.0f} s - video too short or damaged")
    std = np.sqrt(np.maximum(sq / n - (s / n) ** 2, 0))
    H, W = std.shape
    mask = (std > np.percentile(std, 99.5)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    k, labels, stats, cents = cv2.connectedComponentsWithStats(mask, 8)
    min_area, max_side = max(3, int(H * W / 1e6 * 4)), max(12, W // 40)
    cands = []
    for i in range(1, k):
        x, y, w, h, area = stats[i]
        if area < min_area or w > max_side or h > max_side or max(w, h) > 3 * min(w, h):
            continue
        cx, cy = int(cents[i][0]), int(cents[i][1])
        r = max(1, min(w, h) // 3)
        bgr = vmax[cy - r:cy + r + 1, cx - r:cx + r + 1].reshape(-1, 3).mean(axis=0)
        hue, sat, _ = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2HSV)[0][0]
        col = ("white" if sat < 60 else "red" if hue < 10 or hue >= 165 else "amber" if hue < 30
               else "green" if 40 <= hue < 100 else "?")
        cands.append((float(std[labels == i].max()), cx, cy, r, col))
    cands = sorted(cands, reverse=True)[:40]
    img, sc = vmax.copy(), max(1, W // 640)
    lines = [f"{video.name}: {W}x{H}, {fps:.1f} fps   (#0..#{CAND_TOP - 1} must be in the lamp file "
             f"as a lamp or in _not_lamps)"]
    for j, (ps, cx, cy, r, col) in enumerate(cands):
        lines.append(f"  #{j:<2} x={cx:4} y={cy:4} r={r} {col:<6} variation {ps:5.1f}")
        c = {"red": (0, 0, 255), "amber": (0, 200, 255), "green": (0, 255, 0)}.get(col, (255, 255, 255))
        cv2.circle(img, (cx, cy), 6 * sc, c, 1)
        cv2.putText(img, str(j), (cx + 7 * sc, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.35 * sc, c, 1)
    cv2.imwrite(str(out / f"{video.stem}_max.png"), img)
    (out / f"{video.stem}_candidates.txt").write_text("\n".join(lines), encoding="utf-8")
    (out / f"{video.stem}_candidates.json").write_text(json.dumps(
        {"video": video.name, "size": video.stat().st_size,
         "candidates": [{"nr": j, "x": int(cx), "y": int(cy), "r": int(r), "colour": col,
                         "variation": round(float(ps), 1)}
                        for j, (ps, cx, cy, r, col) in enumerate(cands)]}, indent=1), encoding="utf-8")
    print("\n".join(lines))
    print(f"-> {out / f'{video.stem}_max.png'}")


def check_lamps_cmd(a):
    video, out = Path(a.video), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t = video_times(sync_file(video))
    lamps = load_lamps(Path(a.lamps))
    refined, brightness, moved, n_frames, (W, H), vmax = measure_lamps(video, len(t), lamps)
    n = min(len(t), n_frames)
    tk, sig, _info = lamp_signals(t[:n], {k: x[:n] for k, x in brightness.items()})
    issues = check_lamps(refined, moved, sig, {k: _episodes(tk, s[0]) for k, s in sig.items() if s}) + \
        check_candidates(video, Path(a.lamps), [out, Path(a.lamps).parent], refined)
    png = out / f"{video.stem}_lamps.png"
    render_lamps(vmax, refined, png)
    print(f"{video.name} {W}x{H}, lamp file {Path(a.lamps).name}")
    print("\n".join(lamp_table(refined, moved, sig)))
    print("\n".join(f"   {lvl}: {s}" for lvl, s in issues) or "   no findings")
    bad = any(lvl == "ERROR" for lvl, _ in issues)
    print(f"LAMPS: {'ERROR - fix the lamp file' if bad else 'PLAUSIBLE'}\n-> {png}")
    sys.exit(1 if bad else 0)


def frame(a):
    video = Path(a.video)
    t = video_times(sync_file(video))
    idx = int(np.searchsorted(t, a.time))
    cap = cv2.VideoCapture(str(video))
    for _ in range(idx):
        cap.grab()
    ok, f = cap.read()
    cap.release()
    if not ok:
        sys.exit(f"no frame at {a.time} s")
    if a.around:
        x, y = a.around
        y0, x0 = max(0, y - 60), max(0, x - 80)
        f = cv2.resize(f[y0:y0 + 120, x0:x0 + 160], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(a.out, f)
    print(f"frame {idx} at {t[min(idx, len(t) - 1)]:.3f} s -> {a.out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("pairs"); s.add_argument("blf_dir"); s.add_argument("video_dir"); s.set_defaults(fn=pairs)
    s = sub.add_parser("find-lamps"); s.add_argument("video"); s.add_argument("out"); s.set_defaults(fn=find_lamps)
    s = sub.add_parser("check-lamps"); s.add_argument("video"); s.add_argument("lamps"); s.add_argument("out")
    s.set_defaults(fn=check_lamps_cmd)
    s = sub.add_parser("frame"); s.add_argument("video"); s.add_argument("time", type=float); s.add_argument("out")
    s.add_argument("--around", type=int, nargs=2, metavar=("X", "Y")); s.set_defaults(fn=frame)
    s = sub.add_parser("analyze")
    for arg in ("--blf", "--spat", "--video", "--lamps", "--out"):
        s.add_argument(arg, required=True)
    s.add_argument("--max-delay-ms", type=float)
    s.add_argument("--assign", action="append", metavar="HEAD=INTERSECTION:SG",
                   help="signal group the USER named for a head, e.g. ped=8215:13")
    s.add_argument("--explained", action="append", metavar="[HEAD:]FROM[-TO]=TEXT",
                   help="cause the USER confirmed for unexplained changes, e.g. ped:41.0-43.5=truck hides the signal")
    s.add_argument("--finding", action="append", metavar="[HEAD:]FROM[-TO]=TEXT",
                   help="unexplained changes the USER confirmed as real mismatch -> NOT OK")
    s.add_argument("--pair-confirmed", action="store_true", help="USER confirmed that .blf and video belong together")
    s.add_argument("--lamps-confirmed", action="store_true", help="USER confirmed the lamps in <video>_lamps.png")
    s.set_defaults(fn=analyze)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
