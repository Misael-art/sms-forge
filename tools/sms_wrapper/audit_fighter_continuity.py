#!/usr/bin/env python3
"""Check registered pixel regions and single strikes in an observed fight.

Only tests the declared samples. A report is not a verdict on anatomy, FPS,
hit attribution or player experience. See .agent/workflows/playable-fighter.md.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from artifact_registry import SHA, file_ref
from report_output import write_new_report


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value):
    require(type(value) is int and value >= 0, f"inteiro não negativo esperado, recebido {value!r}")
    return value


def check_range(value, limits, label, errors):
    low, high = limits
    require(type(low) is int and type(high) is int and low <= high, f"intervalo inválido em {label}")
    if not low <= value <= high:
        errors.append(f"{label} = {value}, esperado [{low}, {high}]")


def check_poses(root, data, report):
    # Same material and scale contract, translated windows. Projected views
    # with other foreshortening need their own group.
    frames, regions = data["frames"], data["regions"]
    require(len(frames) >= 2 and regions, "faltam poses ou regiões comparáveis")
    seen = set()
    for frame in frames:
        name = frame["name"]
        require(name and name not in seen, "pose ausente ou duplicada")
        seen.add(name)
        require(set(frame["origins"]) == set(regions), f"{name} sem as mesmas regiões")
        with Image.open(file_ref(root, frame["png"])) as source:
            require(source.format == "PNG" and list(source.size) == data["canvas"], f"{name} canvas/PNG")
            image = source.convert("RGBA")
        for key, rule in regions.items():
            x, y = map(integer, frame["origins"][key])
            w, h = map(integer, rule["size"])
            require(w and h and x+w <= image.width and y+h <= image.height, f"{name}/{key} fora da tela")
            rgb = bytes.fromhex(rule["rgb"].removeprefix("#"))
            require(len(rgb) == 3, "RGB inválido")
            pixels = image.load()
            hits = [j*w+i for j in range(h) for i in range(w)
                    if pixels[x+i, y+j] == (*rgb, 255)]
            label = f"{name}/{key}"
            if not hits:
                report["errors"].append(f"{label} sem a cor declarada")
                continue
            cols = [i % w for i in hits]
            obs = dict(count=len(hits), width=max(cols)-min(cols)+1,
                       height=hits[-1]//w-hits[0]//w+1, bottom=y+hits[-1]//w)
            report["regions"].append(dict(pose=name, region=key, **obs))
            limits = rule["limits"]
            require(limits and set(limits) <= obs.keys(), f"{label} sem limites válidos")
            for field, bounds in limits.items():
                check_range(obs[field], bounds, f"{label}/{field}", report["errors"])


def check_strikes(root, data, report):
    # toques.json is an observation exported by the consumer. Bind the
    # independent input bytes and session receipt before interpreting it.
    meta = json.loads(file_ref(root, data["session"]).read_bytes())
    trace = json.loads(file_ref(root, data["trace"]).read_bytes())
    pad = file_ref(root, data["pad"]).read_bytes()
    closed = meta["closed"]
    require(meta["state"] == "closed" and closed["ok"] is True and closed["running"] is False
            and meta["session"] == trace["session"] == closed["session_id"]
            and trace["session"], "sessão divergente ou aberta")
    require(SHA.fullmatch(data["rom"]) and data["rom"] == meta["rom_sha256"] == trace["rom"]
            and trace["inputs"] == data["pad"]["sha256"], "ROM ou comandos divergentes")
    report.update(session=trace["session"], rom=data["rom"], inputs=trace["inputs"])
    require(len(pad) % 2 == 0 and data["cases"], "faltam botões ou casos")
    port = integer(data["port"])
    require(port in (1, 2) and trace.get("port", 1) == port, "porta divergente")
    keys = pad[port-1::2]
    edges = [i for i, k in enumerate(keys) if k & 48 and (not i or not keys[i-1] & 48)]
    require([integer(e["start"]) for e in trace["events"]] == edges, "bordas e eventos divergentes")
    events = {e["start"]: (e, end) for e, end in zip(trace["events"], edges[1:]+[len(keys)])}
    seen = set()
    for case in data["cases"]:
        start = integer(case["start"])
        require(start in events and start not in seen, f"borda ausente ou repetida em {start}")
        seen.add(start)
        e, end = events[start]
        held = next((i-start for i in range(start, end) if not keys[i] & 48), end-start)
        require(keys[start] == integer(e["keys"]) == integer(case["keys"])
                and held == integer(e["held_vdp"]) == integer(case["held_vdp"]),
                f"entrada divergente em {start}")
        label = f"VDP {start}"
        errors = report["errors"]
        if [integer(move) for move in e["moves"]] != [integer(case["move"])]:
            errors.append(f"{label} comando ausente, trocado ou repetido {e['moves']}")
            continue
        for field in ("premature", "wrong_light"):
            if e[field] is not None:
                errors.append(f"{label} {field} +{integer(e[field])}")
        attack, windup, active = (integer(e[k]) for k in ("attack", "windup", "active"))
        if not attack <= windup < active < end-start:
            errors.append(f"{label} ordem ou janela de apresentação inválida")
        check_range(attack, case["attack_vdp"], label + "/attack", errors)
        check_range(active, case["active_vdp"], label + "/active", errors)
        row = dict(start=start, attack=attack, windup=windup, active=active, contact=e["contact"])
        report["strikes"].append(row)
        if "active_minus_contact" in case:
            if e["contact"] is None:
                errors.append(f"{label} contato sem amostra")
                continue
            contact = integer(e["contact"])
            require(attack <= contact < end-start, f"{label} contato fora da ação")
            row["active_minus_contact"] = active-contact
            check_range(active-contact, case["active_minus_contact"], label + "/active-contact", errors)


def audit(root, data):
    require(data["schema"] == "sms_fighter_continuity_v1", "schema inválido")
    require("poses" in data or "strikes" in data, "perfil vazio")
    report = dict(regions=[], strikes=[], errors=[], scope="declared_samples_only")
    if "poses" in data:
        check_poses(root, data["poses"], report)
    if "strikes" in data:
        check_strikes(root, data["strikes"], report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-check", action="store_true")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--require", choices=("poses", "strikes"))
    parser.add_argument("--project-root", type=Path, default=Path("."))
    parser.add_argument("--report-out", type=Path)
    args = parser.parse_args()
    if args.self_check:
        from tests.test_fighter_continuity import exercise
        with TemporaryDirectory() as folder:
            exercise(Path(folder))
        print("[OK] fighter_continuity self-check")
        return 0
    if not args.manifest:
        parser.error("--manifest obrigatório")
    try:
        data = json.loads(args.manifest.read_bytes())
        if args.require:
            require(args.require in data, f"falta o recorte {args.require}")
        report = audit(args.project_root, data)
        if args.report_out:
            write_new_report(args.report_out, report)
        print(json.dumps(report, ensure_ascii=False))
        return int(bool(report["errors"]))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, Image.DecompressionBombError) as exc:
        print(f"[FAIL] fighter_continuity {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
