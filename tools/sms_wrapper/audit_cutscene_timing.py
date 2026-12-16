#!/usr/bin/env python3
"""Check declared timing, registered cels, camera crops and preserved PSG events."""

import argparse
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from audit_psg_quality import decode
from report_output import write_new_report


def verified_path(root, record):
    relative = Path(record["path"])
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root):
        raise ValueError("arquivo fora da raiz do projeto")
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != record["sha256"]:
        raise ValueError(f"SHA divergente em {relative}")
    return path


def read_cel(root, record):
    with Image.open(verified_path(root, record)) as source:
        return source.convert("RGBA")


def integers(values, size):
    return (isinstance(values, list) and len(values) == size
            and all(type(v) is int for v in values))


def valid_box(box, width, height):
    return (integers(box, 4) and 0 <= box[0] < box[2] <= width
            and 0 <= box[1] < box[3] <= height)


def check_camera(spec, root):
    """Compare the declared track, never fit offsets to the captured image."""
    source = read_cel(root, spec["source"])
    if source.getextrema()[3] != (255, 255):
        raise ValueError("use a composição opaca do plano")
    source = source.convert("RGB")
    viewport, boxes = spec["viewport"], spec["boxes"]
    if not integers(viewport, 2) or min(viewport) < 1:
        raise ValueError("viewport inválido")
    w, h = viewport
    if (not isinstance(boxes, list) or not boxes
            or not all(valid_box(b, w, h) for b in boxes)):
        raise ValueError("recortes de câmera inválidos")
    offsets, first, step = spec["offsets"], spec["first_field"], spec["max_step_px"]
    if (not isinstance(offsets, list) or len(offsets) < 2 or type(first) is not int
            or first < 0 or type(step) is not int or step < 1):
        raise ValueError("trajetória inválida")
    previous = None
    for i, pos in enumerate(offsets):
        if (not integers(pos, 2) or not 0 <= pos[0] <= source.width - w
                or not 0 <= pos[1] <= source.height - h):
            raise ValueError(f"campo {first+i} fora da arte")
        if previous and max(abs(a-b) for a, b in zip(pos, previous)) > step:
            raise ValueError(f"salto no campo {first+i}")
        previous = pos
    if all(pos == offsets[0] for pos in offsets):
        raise ValueError("trajetória imóvel")
    path = verified_path(root, spec["rgb24"])
    stride = w * h * 3
    count, tail = divmod(path.stat().st_size, stride)
    if tail or first + len(offsets) > count:
        raise ValueError("RGB24 truncado")
    with path.open("rb") as raw:
        raw.seek(first * stride)
        for i, (x, y) in enumerate(offsets):
            field = Image.frombytes("RGB", (w, h), raw.read(stride))
            for l, t, r, b in boxes:
                expected = source.crop((x+l, y+t, x+r, y+b))
                if expected.tobytes() != field.crop((l, t, r, b)).tobytes():
                    raise ValueError(f"campo {first+i} diverge em {[l,t,r,b]} na posição {[x,y]}")


def check_psg(spec, root):
    """Compare only the prefix and channels contractually preserved."""
    ticks, channels = spec["ticks"], spec["channels"]
    if (type(ticks) is not int or ticks < 1 or not isinstance(channels, list)
            or not channels or any(type(c) is not int or c not in range(4) for c in channels)
            or len(set(channels)) != len(channels)):
        raise ValueError("duração ou canais inválidos")

    def prefix(key):
        events, duration = decode(verified_path(root, spec[key]).read_bytes())
        if duration < ticks:
            raise ValueError(f"{key} termina no tick {duration}, antes de {ticks}")
        selected = [e for e in events if e[0] < ticks and e[2] in channels]
        if {e[2] for e in selected} != set(channels):
            raise ValueError(f"{key} sem eventos em algum canal selecionado")
        return selected

    for a, b in zip_longest(prefix("reference"), prefix("candidate")):
        if a != b:
            raise ValueError(f"primeira divergência PSG (tick, tipo, canal, valor) {a} → {b}")


def check_effect(spec, root, frames, total):
    """Check a dedicated channel's final attenuation per tick, not PCM or intent."""
    channel = spec["channel"]
    window = spec["window"]
    start, stop = frames.get(spec["from"]), frames.get(spec["to"])
    if start is None or stop is None:
        raise ValueError("marca de início ou fim ausente")
    if type(channel) is not int or channel not in range(4):
        raise ValueError("canal inválido")
    if not integers(window, 2) or not 0 <= window[0] < start < stop < window[1] <= total:
        raise ValueError("janela exige margem antes e depois do efeito")
    # Tick 0 is the first non-paused field. No external writes in this window.
    pauses = spec.get("fields_without_tick", [])
    if not isinstance(pauses, list):
        raise ValueError("pausas inválidas")
    previous = skipped = before = resume = 0
    for span in pauses:
        if not integers(span, 2) or not previous <= span[0] < span[1] <= total:
            raise ValueError("pausas inválidas ou sobrepostas")
        left, right = span
        previous = right
        skipped += right - left
        if previous <= window[0]:
            before = skipped
            resume = right - skipped
        elif left < window[1]:
            raise ValueError("pausa dentro da janela do efeito")
    events, duration = decode(verified_path(root, spec["candidate"]).read_bytes())
    if duration != total - skipped:
        raise ValueError(f"relógio PSG: {duration} ticks, esperados {total - skipped}")
    writes = {t: value for t, kind, ch, value in events if kind == "v" and ch == channel}
    level = None
    # Do not assume that an external voice driver restored this channel.
    for tick in range(resume, window[1] - before):
        level = writes.get(tick, level)
        field = tick + before
        if field < window[0]:
            continue
        if level is None:
            raise ValueError(f"atenuação desconhecida no campo {field}")
        active = start <= field < stop
        if (level < 15) != active:
            expected = "ativo" if active else "mudo"
            raise ValueError(f"campo {field}, tick {tick}: canal {channel} deveria estar {expected}")


def pixels(image, box):
    crop = image.crop(box)
    visible = Image.new("RGBA", crop.size)
    visible.alpha_composite(crop)
    return visible.tobytes()


def audit(plan, root):
    errors = []
    if not isinstance(plan, dict) or plan.get("schema") != "sms_cutscene_timing_v1":
        return ["schema: esperado sms_cutscene_timing_v1"]
    total = plan.get("total_frames")
    if type(total) is not int or total < 1:
        return ["total_frames deve ser inteiro positivo"]
    events, relations, regions = (plan.get(key) for key in ("events", "relations", "regions"))
    if not isinstance(events, list) or not events:
        return ["events deve conter as marcas da cena"]
    if not isinstance(relations, list) or not isinstance(regions, list):
        return ["relations e regions devem ser listas"]
    frames = {}
    for event in events:
        name = event.get("id") if isinstance(event, dict) else None
        if not isinstance(name, str) or not name.strip() or name in frames:
            errors.append("marca sem identificador único")
            continue
        frame = event.get("frame")
        if type(frame) is not int or not 0 <= frame < total:
            errors.append(f"{name}: quadro fora da cena")
            continue
        frames[name] = frame
    for relation in relations:
        if not isinstance(relation, dict):
            errors.append("relação inválida")
            continue
        first, second = relation.get("from"), relation.get("to")
        bounds = relation.get("gap")
        if (not isinstance(first, str) or not isinstance(second, str) or first == second
                or first not in frames or second not in frames or not isinstance(bounds, list)
                or len(bounds) != 2 or any(type(edge) is not int for edge in bounds)
                or not 0 <= bounds[0] <= bounds[1]):
            errors.append(f"relação inválida entre {first} e {second}")
            continue
        gap = frames[second] - frames[first]
        if not bounds[0] <= gap <= bounds[1]:
            errors.append(f"{first} → {second}: intervalo {gap}, esperado {bounds}")
    for region in regions:
        name = region.get("id", "?") if isinstance(region, dict) else "?"
        try:
            reference = read_cel(root, region["reference"])
            box = region["box"]
            expect = region["expect"]
            comparisons = region["comparisons"]
            if (not valid_box(box, reference.width, reference.height)
                    or expect not in ("equal", "changes")
                    or not isinstance(comparisons, list) or not comparisons):
                raise ValueError("recorte, expectativa ou cels inválidos")
            before = pixels(reference, box)
            for item in comparisons:
                cel = read_cel(root, item)
                if cel.size != reference.size:
                    raise ValueError("cels com dimensões diferentes")
                if (pixels(cel, box) == before) != (expect == "equal"):
                    errors.append(f"{name}: esperado {expect} em {item['path']}")
        except (KeyError, OSError, TypeError, ValueError) as error:
            errors.append(f"{name}: {error}")
    if "continuity" in plan:
        checks = {"camera": check_camera, "psg": check_psg,
                  "psg_effect": lambda spec, base: check_effect(spec, base, frames, total)}
        specs = plan["continuity"]
        if not isinstance(specs, dict) or not specs or not specs.keys() <= checks.keys():
            errors.append("continuity exige camera, psg ou psg_effect")
        else:
            for key, spec in specs.items():
                try:
                    checks[key](spec, root)
                except (KeyError, OSError, TypeError, ValueError) as error:
                    errors.append(f"{key}: {error}")
    return errors


def continuity_fixture(root):
    def record(name):
        return {"path": name, "sha256": sha256((root / name).read_bytes()).hexdigest()}

    source = Image.frombytes("RGB", (2, 4), bytes(range(24)))
    source.save(root / "sheet.png")
    (root / "capture.rgb").write_bytes(b"".join(
        source.crop((0, y, 2, y+2)).tobytes() for y in range(3)))
    # Different WAIT packing and noise. Only tone 0 must be identical.
    for name, tail in (("a.psg", [0xe4, 0x3b]), ("b.psg", [0xe5, 0x39, 0x39])):
        (root / name).write_bytes(bytes([0x81, 0x42, 0x92, *tail, 0]))
    (root / "fx.psg").write_bytes(bytes([0x38, 0xff, 0x38, 0xf2, 0x39, 0xff, 0x38, 0]))
    return {"schema": "sms_cutscene_timing_v1", "total_frames": 6,
            "events": [{"id": "open", "frame": 3}, {"id": "clear", "frame": 5}],
            "relations": [], "regions": [],
            "continuity": {
                "psg_effect": {"candidate": record("fx.psg"), "channel": 3,
                               "window": [2, 6], "from": "open", "to": "clear",
                               "fields_without_tick": [[1, 2]]},
                "camera": {"source": record("sheet.png"), "rgb24": record("capture.rgb"),
                           "viewport": [2, 2], "first_field": 0, "max_step_px": 1,
                           "boxes": [[0, 0, 2, 2]], "offsets": [[0, 0], [0, 1], [0, 2]]},
                "psg": {"reference": record("a.psg"), "candidate": record("b.psg"),
                        "ticks": 4, "channels": [0]}}}


def self_check():
    with TemporaryDirectory() as directory:
        root = Path(directory)

        def cel(name, eye, hair):
            image = Image.new("RGBA", (4, 2))
            image.putpixel((0, 0), eye)
            image.putpixel((3, 1), hair)
            path = root / name
            image.save(path)
            return {"path": name, "sha256": sha256(path.read_bytes()).hexdigest()}

        light = (255, 170, 85, 255)
        shade = (85, 0, 0, 255)
        before = cel("before.png", light, shade)
        after = cel("after.png", light, light)
        changed = cel("changed.png", shade, light)
        face = {"id": "face", "reference": before, "box": [0, 0, 2, 1],
                "expect": "equal", "comparisons": [after]}
        tip = {"id": "tip", "reference": before, "box": [3, 1, 4, 2],
               "expect": "changes", "comparisons": [after]}
        plan = {"schema": "sms_cutscene_timing_v1", "total_frames": 30,
                "events": [{"id": "gesture", "frame": 10}, {"id": "sound", "frame": 10}],
                "relations": [{"from": "gesture", "to": "sound", "gap": [0, 0]}],
                "regions": [face, tip]}
        assert not audit(plan, root)
        plan["events"][1]["frame"] += 1
        face["comparisons"] = [changed]
        tip["comparisons"] = [before]
        errors = audit(plan, root)
        assert len(errors) == 3 and all(term in str(errors) for term in ("intervalo", "face", "tip"))
        face["comparisons"] = [{**after, "sha256": before["sha256"]}]
        assert any("SHA divergente" in error for error in audit(plan, root))
        plan["events"][1]["frame"] = 30
        assert any("fora da cena" in error for error in audit(plan, root))
        plan = continuity_fixture(root)
        assert not audit(plan, root)
        for key, bad, message in (
            ("camera", {"offsets": [[0, 0], [0, 2], [0, 2]]}, "salto"),
            ("camera", {"offsets": [[0, 0], [0, 0], [0, 1]]}, "campo 1 diverge"),
            ("camera", {"first_field": 1}, "truncado"),
            ("camera", {"boxes": []}, "recortes"),
            ("psg", {"ticks": 5}, "termina"),
            ("psg", {"channels": [1]}, "sem eventos"),
            ("psg", {"channels": [0, 3]}, "divergência"),
            ("psg_effect", {"channel": 0}, "desconhecida"),
            ("psg_effect", {"window": [3, 6]}, "margem"),
            ("psg_effect", {"fields_without_tick": []}, "relógio"),
            ("psg_effect", {"fields_without_tick": [[2, 3]]}, "dentro da janela"),
            ("psg_effect", {"fields_without_tick": [[0, 2], [1, 2]]}, "sobrepostas"),
        ):
            specs = plan["continuity"]
            changed = {**specs, key: {**specs[key], **bad}}
            assert message in str(audit({**plan, "continuity": changed}, root))
        for index, changed_frame, message in ((0, 4, "campo 3"), (1, 4, "campo 4")):
            altered = continuity_fixture(root)
            altered["events"][index]["frame"] = changed_frame
            assert message in str(audit(altered, root))
        assert audit({**plan, "continuity": {}}, root)
        assert audit({**plan, "continuity": {"typo": {}}}, root)
        plan["continuity"]["camera"]["rgb24"]["sha256"] = "0" * 64
        assert "SHA divergente" in str(audit(plan, root))
    print("[SELF-CHECK OK] câmera, PSG, efeito após pausa, atraso de um quadro, rosto alterado, vento imóvel, SHA e limite da cena")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--report-out", type=Path)
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        return self_check()
    if args.manifest is None:
        parser.error("--manifest obrigatório")
    try:
        data = args.manifest.read_bytes()
        plan = json.loads(data)
        errors = audit(plan, args.project_root.resolve())
        if args.report_out:
            write_new_report(args.report_out, {"scope": "plan_and_registered_cels",
                             "continuity_requested": list(plan["continuity"]) if isinstance(plan, dict)
                             and isinstance(plan.get("continuity"), dict) else [],
                             "manifest_sha256": sha256(data).hexdigest(),
                             "passed": not errors, "problems": errors})
    except (OSError, ValueError) as error:
        print(f"[FAIL] {error}")
        return 2
    for error in errors:
        print(f"[FAIL] {error}")
    if not errors:
        print("[PASS] verificações declaradas no manifesto", *plan.get("continuity", {}))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
