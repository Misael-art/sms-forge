"""Tiny synthetic swatches and controller samples. Never production art."""
from hashlib import sha256
import json

from PIL import Image

from audit_fighter_continuity import audit


def fixture(root, fault=""):
    def ref(name, data):
        (root / name).write_bytes(data)
        return dict(path=name, sha256=sha256(data).hexdigest())

    frames = []
    for i, name in enumerate(("standing", "low")):
        path = root / f"{name}.png"
        im = Image.new("RGB", (8, 8))
        width = 4 if i and fault == "growth" else 2
        im.paste("#ffaa55", (1, i+1, 1+width, i+3))
        im.save(path)
        frames.append(dict(name=name, png=dict(path=path.name, sha256=sha256(path.read_bytes()).hexdigest()),
                           origins=dict(face=[1, i+1])))
    rule = dict(rgb="#ffaa55", size=[5, 4], limits=dict(width=[2, 2], count=[4, 4]))
    poses = dict(canvas=[8, 8], regions=dict(face=rule), frames=frames)
    pad = ref("pad", bytes([0, 0, 24, 0, 24, 0]+[0]*18))
    meta = dict(rom_sha256="a"*64, session="one", state="closed",
                closed=dict(session_id="one", ok=True, running=False))
    e = dict(keys=24, start=1, held_vdp=2, moves=[1], attack=2, windup=3, active=6,
             contact=6, premature=None, wrong_light=None)
    if fault == "late":
        e["contact"] = 4
    if fault == "flash":
        e.update(premature=1, wrong_light=1)
    if fault == "missing":
        e["contact"] = None
    if fault == "repeat":
        e["moves"].append(1)
    trace = dict(rom=meta["rom_sha256"], session="two" if fault == "session" else "one",
                 inputs=pad["sha256"], events=[e])
    case = dict(start=1, keys=24, held_vdp=2, move=1, attack_vdp=[1, 2],
                active_vdp=[5, 7], active_minus_contact=[0, 0])
    strikes = dict(rom=trace["rom"], port=1, cases=[case], pad=pad,
                   trace=ref("trace.json", json.dumps(trace).encode()),
                   session=ref("session.json", json.dumps(meta).encode()))
    return dict(schema="sms_fighter_continuity_v1", poses=poses, strikes=strikes)


def exercise(root):
    result = audit(root, fixture(root))
    assert not result["errors"] and len(result["regions"]) == 2
    assert result["strikes"][0]["active_minus_contact"] == 0
    for fault, reason in (("growth", "width"), ("flash", "wrong_light"), ("late", "active-contact"),
                          ("repeat", "repetido"), ("missing", "sem amostra")):
        errors = audit(root, fixture(root, fault))["errors"]
        assert any(reason in line for line in errors), (fault, errors)
    for fault in ("session", "stale", "pad", "crop"):
        data = fixture(root, fault)
        if fault == "stale":
            (root / "low.png").write_bytes(b"stale")
        if fault == "pad":
            data["strikes"]["cases"][0]["held_vdp"] += 1
        if fault == "crop":
            data["poses"]["frames"][1]["origins"]["face"] = [7, 0]
        try:
            audit(root, data)
        except ValueError:
            continue
        raise AssertionError(fault)


def test_profiles(tmp_path):
    exercise(tmp_path)
