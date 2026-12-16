#!/usr/bin/env python3
"""Require complete, hash-bound human review axes for SMS art.

This gate validates that a reviewer inspected every declared art axis and that
the candidate cannot be promoted while any axis is failed/pending or owner
approval is absent. It does not infer artistic correctness from pixels.

Usage:
  audit_art_review_checklist.py --manifest <checklist.json> --project-root <dir>
  audit_art_review_checklist.py --manifest <checklist.json> --verify-hashes
  audit_art_review_checklist.py --manifest <checklist.json> --require-cel-cutscene
  audit_art_review_checklist.py --self-check

Exit: 0 passed | 1 invalid/failed | 2 review pending | 3 usage error
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile


SCHEMA = "sms_art_review_checklist_v1"
STATUSES = ("pass", "fail", "pending", "needs_evidence", "not_applicable")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
PIXEL_SPRITE_KINDS = {"pixel_sprite_sheet", "pixel_sprite_roster_board"}
TEMPORAL_SCHEMA = "sms_art_temporal_review_v1"
TEMPORAL_METHODS = {
    "image_inspection": {"still", "framewise"},
    "frame_analysis": {"framewise"},
    "order_exposure": {"timeline"},
    "continuous_motion": {"continuous"},
    "rom_presentation": {"rom_framewise", "rom_continuous"},
    "owner_acceptance": {"owner_decision"},
}
PIXEL_SPRITE_REQUIRED_AXES = {
    "pixel_clusters",
    "face_detail_readability",
    "outline_and_cutout",
    "material_shading",
    "material_shadow_flow_coherence",
    "semantic_palette_role_confinement",
    "hand_weapon_attachment",
    "equipment_geometry",
    "frame_pose_integrity",
    "native_size_readability",
}
CONCEPT_SHEET_REQUIRED_AXES = {
    "document_and_layout",
    "artist_reference_and_scope",
    "distinctive_style_signature",
    "pose_anatomy_and_joint_continuity",
    "visual_cohesion_and_distinction",
}
CEL_CUTSCENE_KIND = "sms_cel_cutscene"
CEL_CUTSCENE_AXES = {
    "palette_before_art", "material_shadow_flow_coherence",
    "semantic_palette_role_confinement", "pixel_clusters",
    "native_size_readability", "layered_motion",
}


def _is_sha(value):
    return isinstance(value, str) and bool(SHA256_RE.fullmatch(value))


def _file_sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _verify_ref(reference, label, root, verify_hashes, problems):
    if not isinstance(reference, dict):
        problems.append(f"{label}: reference must be an object")
        return
    path = reference.get("path")
    expected = reference.get("sha256")
    if not isinstance(path, str) or not path.strip():
        problems.append(f"{label}: path missing")
    if not _is_sha(expected):
        problems.append(f"{label}: invalid/missing sha256")
    if verify_hashes and isinstance(path, str) and path.strip():
        full = path if os.path.isabs(path) else os.path.join(root, path)
        if not os.path.isfile(full):
            problems.append(f"{label}: file missing: {path}")
        elif _is_sha(expected) and _file_sha(full) != expected:
            problems.append(f"{label}: sha256 mismatch: {path}")


def _audit_cel_cutscene(proof, asset, root, problems):
    """Check palette, sampled flat planes and exact registered alpha composite."""
    from PIL import Image

    def read_png(ref, label):
        _verify_ref(ref, label, root, True, problems)
        with Image.open(os.path.join(root, ref["path"])) as png:
            if png.format != "PNG":
                raise ValueError(f"{label}: PNG required")
            return png.convert("RGBA")

    def color(code):
        if type(code) is not int or not 0 <= code <= 63:
            raise ValueError("CRAM color must be an integer from 0 to 63")
        return tuple(85 * ((code >> shift) & 3) for shift in (0, 2, 4)) + (255,)

    def palette(codes, limit):
        if not isinstance(codes, list) or not 1 <= len(codes) <= limit:
            raise ValueError(f"palette requires 1–{limit} opaque CRAM entries")
        entries = set(map(color, codes))
        if len(entries) != len(codes):
            raise ValueError("duplicate CRAM entries")
        return entries

    def check_pixels(image, allowed, *, transparent=False):
        read_pixels = getattr(image, "get_flattened_data", image.getdata)
        pixels = set(read_pixels())
        opaque = {pixel for pixel in pixels if pixel[3] == 255}
        if not opaque or opaque - allowed or any(p[3] not in (0, 255) for p in pixels):
            raise ValueError("empty layer, non-binary alpha or pixel outside planned CRAM")
        if transparent != any(p[3] == 0 for p in pixels):
            raise ValueError("background must be opaque and foreground must have transparency")
        return len(opaque)

    def crop(image, box):
        x0, y0, x1, y1 = box
        if (any(type(n) is not int for n in box) or
                not (0 <= x0 < x1 <= image.width and 0 <= y0 < y1 <= image.height)):
            raise ValueError("sample box outside image")
        return image.crop(box)

    def singletons(image):
        width, height = image.size
        values = image.load()
        return sum(
            all(values[x, y] != values[nx, ny]
                for ny in range(max(y - 1, 0), min(y + 2, height))
                for nx in range(max(x - 1, 0), min(x + 2, width))
                if (nx, ny) != (x, y))
            for y in range(height) for x in range(width)
        )

    try:
        for name in ("authorship_plan", "motion_plan"):
            _verify_ref(proof[name], f"cutscene_cel.{name}", root, True, problems)
        p0 = palette(proof["p0"], 16)
        p1 = palette(proof["p1_opaque"], 15)
        layers = {"background": read_png(proof["background"], "cutscene_cel.background")}
        counts = {"background": check_pixels(layers["background"], p0 | p1)}
        composed = layers["background"].copy()
        foreground = proof["foreground"]
        if not isinstance(foreground, list) or not foreground:
            raise ValueError("separate foreground PNGs required")
        for layer in foreground:
            name = layer["id"]
            if not isinstance(name, str) or not name.strip() or name in layers:
                raise ValueError("foreground requires unique layer IDs")
            image = read_png(layer, f"cutscene_cel.{name}")
            x, y = layer["origin"]
            if (type(x) is not int or type(y) is not int or not
                    (0 <= x <= composed.width - image.width and 0 <= y <= composed.height - image.height)):
                raise ValueError(f"{name}: unregistered layer outside composition")
            plane = layer["plane"]
            if plane not in ("background", "sprite"):
                raise ValueError(f"{name}: plane must be background or sprite")
            counts[name] = check_pixels(image, p1 if plane == "sprite" else p0 | p1,
                                         transparent=True)
            layers[name] = image
            composed.alpha_composite(image, (x, y))
        candidate = read_png(asset, "cutscene_cel.composition")
        if (candidate.size, candidate.tobytes()) != (composed.size, composed.tobytes()):
            raise ValueError("candidate differs from the registered PNG composition")

        sampled = set()
        for sample in proof["flat_samples"]:
            name = sample["layer"]
            if not isinstance(sample["material"], str) or not sample["material"].strip():
                raise ValueError("flat sample requires a material name")
            patch = crop(layers[name], sample["box"])
            if patch.getcolors(1) != [(patch.width * patch.height, color(sample["cram"]))]:
                raise ValueError(f"{name}: shade sample is not a solid planned color")
            sampled.add(name)
        if sampled != layers.keys():
            raise ValueError("flat material samples required on every layer")

        mode = proof["mode"]
        if mode not in ("new_art", "grain_correction"):
            raise ValueError("mode must be new_art or grain_correction")
        result = {"opaque_colors_by_layer": counts, "flat_samples": len(proof["flat_samples"])}
        if mode == "grain_correction":
            comparison = proof["comparison"]
            before = read_png(comparison["before"], "cutscene_cel.comparison.before")
            if before.size != candidate.size:
                raise ValueError("grain comparison requires aligned, equal-size before and after")
            box = comparison["box"]
            result["isolated_pixels"] = {"before": singletons(crop(before, box)),
                                         "after": singletons(crop(candidate, box))}
        return result
    except (KeyError, TypeError, ValueError, OSError) as exc:
        problems.append(f"cutscene_cel: {exc}")
        return None


def _audit_edit_boundary(boundary, root, problems):
    """Exact indexed delta inside authorized rectangles, not artistic repair."""
    if not isinstance(boundary, dict):
        problems.append("edit_boundary must be an object")
        return
    for role in ("before", "after"):
        _verify_ref(boundary.get(role), f"edit_boundary.{role}", root, True, problems)
    try:
        from PIL import Image
        with Image.open(os.path.join(root, boundary["before"]["path"])) as before, Image.open(
                os.path.join(root, boundary["after"]["path"])) as after:
            if (before.mode != "P" or after.mode != "P" or before.size != after.size or
                    before.getpalette() != after.getpalette() or
                    before.info.get("transparency") != after.info.get("transparency")):
                raise ValueError("indexed mode, size, palette and transparency must stay exact")
            rectangles = boundary.get("rectangles")
            if not isinstance(rectangles, list) or not rectangles:
                raise ValueError("authorized rectangles required")
            w, h = before.size
            for rect in rectangles:
                if (not isinstance(rect, list) or len(rect) != 4 or any(type(n) is not int for n in rect) or
                        not 0 <= rect[0] < rect[2] <= w or not 0 <= rect[1] < rect[3] <= h):
                    raise ValueError("invalid rectangle; use [x0,y0,x1,y1), image coordinates")
            outside = sum(a != b and not any(r[0] <= i % w < r[2] and r[1] <= i // w < r[3]
                                           for r in rectangles)
                          for i, (a, b) in enumerate(zip(before.tobytes(), after.tobytes())))
            if outside:
                problems.append(f"edit_boundary: {outside} changed indices outside authorized region")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        problems.append(f"edit_boundary: {exc}")


def audit_temporal(manifest, project_root=".", verify_hashes=False):
    """Check custody and declared observation scope, never perception or beauty.

    Missing perception is a valid pending result. All six axes remain visible;
    a technical observation cannot be used as an artistic or owner verdict.
    Historical review documents are referenced intact, not rewritten as passes.
    """
    problems, failed, pending = [], [], []
    if "edit_boundary" in manifest:
        _audit_edit_boundary(manifest["edit_boundary"], project_root, problems)
    subjects = manifest.get("subjects", {})
    if not isinstance(subjects, dict):
        subjects = {}
    if "source" not in subjects:
        problems.append("subjects.source required")
    for role, ref in subjects.items():
        if role not in {"source", "sms", "rom"}:
            problems.append(f"unknown subject role: {role}")
        _verify_ref(ref, f"subjects.{role}", project_root, verify_hashes, problems)
    producer = manifest.get("producer")
    if not isinstance(producer, str) or not producer.strip():
        problems.append("producer required")
    sequence = manifest.get("sequence", {})
    if not isinstance(sequence, dict):
        sequence = {}
    expected = sequence.get("expected_ids")
    actual = sequence.get("actual_ids")
    if (not isinstance(expected, list) or not expected or
            any(not isinstance(x, str) or not x for x in expected)):
        problems.append("sequence.expected_ids must be non-empty IDs")
    if actual != expected:
        problems.append("sequence: incomplete or reordered output")
    durations = sequence.get("duration_ticks")
    if (not isinstance(durations, list) or not isinstance(expected, list) or
            len(durations) != len(expected) or
            any(type(n) is not int or n < 1 for n in durations)):
        problems.append("sequence.duration_ticks: positive integer per element required")
    if not sequence.get("tick_definition"):
        problems.append("sequence.tick_definition required")
    if (not isinstance(sequence.get("expected_terminal"), str) or
            not sequence.get("expected_terminal") or
            sequence.get("terminal") != sequence.get("expected_terminal")):
        problems.append("sequence: terminal missing or inconsistent")
    # Optional declared registration records. Pose travel and occlusion are
    # legitimate; scale changes need their own authored contract, not per-pose fit.
    registration = sequence.get("registration", [])
    if not isinstance(registration, list):
        problems.append("sequence.registration must be a list")
    elif registration:
        if [r.get("id") for r in registration if isinstance(r, dict)] != expected:
            problems.append("registration must cover ordered elements")
        scales = []
        for row in registration:
            scale = row.get("scale") if isinstance(row, dict) else None
            if (not isinstance(scale, list) or len(scale) != 2 or
                    any(type(n) is not int or n < 1 for n in scale)):
                problems.append("registration.scale requires positive rational")
            else:
                from fractions import Fraction
                scales.append(Fraction(*scale))
            offset = row.get("offset") if isinstance(row, dict) else None
            if (not isinstance(offset, list) or len(offset) != 2 or
                    any(type(n) is not int for n in offset) or not row.get("rationale")):
                problems.append("registration requires offset and authored rationale")
        if len(set(scales)) > 1:
            problems.append("registration: per-pose scale drift")

    observations = manifest.get("observations", [])
    if not isinstance(observations, list):
        observations = []
        problems.append("observations must be a list")
    by_id = {}
    methods = set().union(*TEMPORAL_METHODS.values()) | {"fps", "framebuffer_match"}
    for obs in observations:
        if not isinstance(obs, dict) or not isinstance(obs.get("id"), str):
            problems.append("observation id required")
            continue
        oid = obs["id"]
        if not oid or oid in by_id:
            problems.append("observation id empty/duplicate")
        by_id[oid] = obs
        target = subjects.get(obs.get("target")) if isinstance(obs.get("target"), str) else None
        if not isinstance(target, dict) or obs.get("subject_sha256") != target.get("sha256"):
            problems.append(f"{oid}: stale/wrong subject SHA")
        method = obs.get("method")
        if not isinstance(method, str) or method not in methods:
            problems.append(f"{oid}: invalid observation method")
            continue
        if not isinstance(obs.get("reviewer"), str) or not obs.get("reviewer"):
            problems.append(f"{oid}: reviewer required")
        _verify_ref(obs.get("report"), f"{oid}.report", project_root, verify_hashes, problems)
        if method != "owner_decision":
            _verify_ref(obs.get("media"), f"{oid}.media", project_root, verify_hashes, problems)
        # Inspect machine-readable report bindings as well as the wrapper's
        # assertions. Opaque prose and a valid hash alone cannot close an axis.
        if verify_hashes and isinstance(obs.get("report"), dict):
            report_path = obs["report"].get("path")
            try:
                if not isinstance(report_path, str):
                    raise ValueError("missing report path")
                with open(os.path.join(project_root, report_path), encoding="utf-8") as stream:
                    document = json.load(stream)
                if not isinstance(document, dict):
                    raise ValueError("report must be an object")
                if method == "owner_decision":
                    if (document.get("actor_role") != "owner" or
                            document.get("decision") != obs.get("decision")):
                        problems.append(f"{oid}: owner report decision/role contradicts observation")
                    if ("duration_ticks" in document and
                            document["duration_ticks"] != sequence.get("duration_ticks")):
                        problems.append(f"{oid}: owner-approved timing differs from sequence")
                for key in ("subject_sha256", "rom_sha256"):
                    if key in document and document[key] != obs.get(key):
                        problems.append(f"{oid}: report {key} conflicts with observation")
                refs = document.get("artifacts", [])
                report_hashes = {r.get("sha256") for r in refs
                                 if isinstance(r, dict) and _is_sha(r.get("sha256"))} if isinstance(refs, list) else set()
                media = obs.get("media", {})
                identity = obs.get("subject_sha256") if method == "owner_decision" else (
                    media.get("sha256") if isinstance(media, dict) else None)
                if not _is_sha(identity) or (identity not in report_hashes and identity != document.get(
                        "subject_sha256" if method == "owner_decision" else "media_sha256")):
                    problems.append(f"{oid}: report does not bind inspected artifact")
                if method in {"continuous", "rom_continuous"}:
                    conclusion = document.get("full_conclusion", {})
                    if (document.get("continuous_playback_perceived_by_this_agent") is False or
                            isinstance(conclusion, dict) and conclusion.get("final_temporal_approval") is False):
                        problems.append(f"{oid}: report explicitly leaves perception unapproved")
            except (OSError, ValueError) as exc:
                problems.append(f"{oid}: report unreadable: {exc}")
        if method in {"continuous", "rom_continuous"}:
            if obs.get("normal_speed_perceived") is not True:
                problems.append(f"{oid}: continuous observation requires perceived normal-speed playback")
            allowed = {"realtime"} if obs.get("target") == "rom" or method == "rom_continuous" else {"authored_preview", "realtime"}
            if obs.get("capture_mode") not in tuple(allowed):
                problems.append(f"{oid}: stepping/unknown capture cannot prove real-time motion")
        if method.startswith("rom_") or obs.get("target") == "rom":
            rom = subjects.get("rom", {})
            if (not isinstance(rom, dict) or not _is_sha(obs.get("rom_sha256")) or
                    obs.get("rom_sha256") != rom.get("sha256") or not obs.get("session_id")):
                problems.append(f"{oid}: ROM identity/session missing or stale")
        if method.startswith("rom_") and obs.get("target") != "rom":
            problems.append(f"{oid}: ROM observation must target rom")
        if method == "owner_decision" and (obs.get("reviewer") == producer or
                                           obs.get("decision") not in ("accepted", "rejected")):
            problems.append(f"{oid}: explicit owner decision required; producer cannot approve")

    axes = manifest.get("axes", {})
    if not isinstance(axes, dict):
        axes = {}
    if set(axes) != set(TEMPORAL_METHODS):
        problems.append("axes must contain exactly the six temporal checkpoint axes")
    for axis, allowed in TEMPORAL_METHODS.items():
        row = axes.get(axis)
        if not isinstance(row, dict):
            problems.append(f"{axis}: axis record required")
            continue
        status = row.get("status")
        if status not in ("pass", "fail", "needs_evidence") or not row.get("note"):
            problems.append(f"{axis}: status/note required")
        ids = row.get("observation_ids", [])
        if not isinstance(ids, list) or any(not isinstance(x, str) or x not in by_id for x in ids):
            problems.append(f"{axis}: unknown observation IDs")
            continue
        if status in ("pass", "fail"):
            if not ids or any(by_id[x].get("method") not in tuple(allowed) for x in ids):
                problems.append(f"{axis}: observation method cannot support this verdict")
            if axis == "owner_acceptance" and any(
                    by_id[x].get("decision") != ("accepted" if status == "pass" else "rejected") for x in ids):
                problems.append("owner_acceptance: decision conflicts with verdict")
        if status == "fail":
            failed.append(axis)
        elif status == "needs_evidence":
            pending.append(axis)
    decision = manifest.get("next_decision")
    if decision not in ("keep_control", "keep", "adjust_exposures", "repair_pose"):
        problems.append("next_decision required")
    if decision in ("adjust_exposures", "repair_pose") and not manifest.get("observed_defect"):
        problems.append("artistic change needs an observed defect")
    if decision == "keep" and (failed or pending):
        problems.append("pending/failed review can keep_control, not accept keep")
    closed = manifest.get("owner_decision_closed", False)
    if not isinstance(closed, bool):
        problems.append("owner_decision_closed must be boolean")
    if closed:
        owner_axis = axes.get("owner_acceptance", {})
        if not isinstance(owner_axis, dict) or owner_axis.get("status") != "pass":
            problems.append("owner closure requires supported owner_acceptance pass")
        if manifest.get("owner_request"):
            problems.append("closed owner decision cannot request the same approval again")
    status, code = ("fail", 1) if problems or failed else (("pending", 2) if pending else ("pass", 0))
    return {"schema": "sms_art_temporal_review_report_v1", "status": status,
            "exit_code": code, "problems": problems, "failed_axes": failed,
            "pending_axes": pending, "next_decision": decision,
            "owner_decision_closed": closed and not problems and "owner_acceptance" not in failed,
            "claim_ceiling": "declared_observation_scope_and_custody_only; not perception_authentication_or_artistic_quality"}


def audit(manifest, project_root=".", verify_hashes=False, *, require_cel_cutscene=False):
    if (not require_cel_cutscene and isinstance(manifest, dict) and
            manifest.get("schema") == TEMPORAL_SCHEMA):
        return audit_temporal(manifest, project_root, True)
    problems, failures, pending = [], [], []
    if not isinstance(manifest, dict):
        return {"status": "fail", "exit_code": 1, "problems": ["manifest must be an object"]}
    if manifest.get("schema") != SCHEMA:
        problems.append(f"schema must be {SCHEMA}")

    asset = manifest.get("asset")
    asset_kind = asset.get("kind") if isinstance(asset, dict) else None
    is_cutscene = asset_kind == CEL_CUTSCENE_KIND
    if require_cel_cutscene and not is_cutscene:
        problems.append(f"asset.kind must be {CEL_CUTSCENE_KIND} for cutscene curation")
    verify_hashes = verify_hashes or is_cutscene
    _verify_ref(asset, "asset", project_root, verify_hashes, problems)
    if isinstance(asset, dict) and not asset.get("kind"):
        problems.append("asset: kind missing")

    evidence = manifest.get("source_evidence")
    _verify_ref(evidence, "source_evidence", project_root, verify_hashes, problems)

    required_characters = manifest.get("required_characters")
    required_axes = manifest.get("required_axes")
    if not isinstance(required_characters, list) or not required_characters:
        problems.append("required_characters must be a non-empty list")
        required_characters = []
    if len(set(required_characters)) != len(required_characters):
        problems.append("required_characters contains duplicates")
    if not isinstance(required_axes, list) or not required_axes:
        problems.append("required_axes must be a non-empty list")
        required_axes = []
    if len(set(required_axes)) != len(required_axes):
        problems.append("required_axes contains duplicates")
    cutscene_result = None
    if asset_kind in PIXEL_SPRITE_KINDS:
        missing_pixel_axes = sorted(PIXEL_SPRITE_REQUIRED_AXES - set(required_axes))
        if missing_pixel_axes:
            problems.append(
                "pixel sprite review requires explicit micro-axes: "
                + ", ".join(missing_pixel_axes))
    elif is_cutscene:
        missing_cel_axes = sorted(CEL_CUTSCENE_AXES - set(required_axes))
        if missing_cel_axes:
            problems.append("cutscene review requires explicit axes: " + ", ".join(missing_cel_axes))
        cutscene_result = _audit_cel_cutscene(manifest.get("cutscene_cel"), asset,
                                             project_root, problems)
    elif asset_kind == "character_concept_model_sheet":
        missing_concept_axes = sorted(CONCEPT_SHEET_REQUIRED_AXES - set(required_axes))
        if missing_concept_axes:
            problems.append(
                "concept model sheet review requires explicit axes: "
                + ", ".join(missing_concept_axes))
    elif isinstance(asset_kind, str) and asset_kind.startswith("pixel_sprite_"):
        problems.append(f"asset: unsupported pixel sprite kind {asset_kind!r}")

    characters = manifest.get("characters")
    if not isinstance(characters, list):
        problems.append("characters must be a list")
        characters = []
    by_id = {}
    for character in characters:
        if not isinstance(character, dict):
            problems.append("character row must be an object")
            continue
        char_id = character.get("id")
        if not isinstance(char_id, str) or not char_id:
            problems.append("character id missing")
            continue
        if char_id in by_id:
            problems.append(f"duplicate character id: {char_id}")
            continue
        by_id[char_id] = character

    missing = sorted(set(required_characters) - set(by_id))
    unexpected = sorted(set(by_id) - set(required_characters))
    if missing:
        problems.append(f"required characters missing: {', '.join(missing)}")
    if unexpected:
        problems.append(f"unexpected characters: {', '.join(unexpected)}")

    axis_counts = {status: 0 for status in STATUSES}
    for char_id in required_characters:
        character = by_id.get(char_id)
        if not character:
            continue
        refs = character.get("references")
        if not isinstance(refs, list) or not refs:
            problems.append(f"{char_id}: at least one source reference is required")
        else:
            for index, reference in enumerate(refs):
                _verify_ref(reference, f"{char_id}.references[{index}]",
                            project_root, verify_hashes, problems)

        observed = character.get("observed_defects")
        revisions = character.get("revision_notes")
        if not isinstance(observed, list):
            problems.append(f"{char_id}: observed_defects must be a list")
        if not isinstance(revisions, list):
            problems.append(f"{char_id}: revision_notes must be a list")

        axis_rows = character.get("review_axes")
        if not isinstance(axis_rows, dict):
            problems.append(f"{char_id}: review_axes must be an object")
            continue
        for axis in required_axes:
            row = axis_rows.get(axis)
            if not isinstance(row, dict):
                problems.append(f"{char_id}: review axis missing: {axis}")
                continue
            status = row.get("status")
            note = row.get("note")
            if status not in STATUSES:
                problems.append(f"{char_id}.{axis}: invalid status {status!r}")
                continue
            axis_counts[status] += 1
            if not isinstance(note, str) or not note.strip():
                problems.append(f"{char_id}.{axis}: reviewer note required")
            if status == "not_applicable" and asset_kind == "character_concept_model_sheet" and axis == "document_and_layout":
                problems.append(f"{char_id}.{axis}: concept sheet layout cannot be exempted")
            if status == "not_applicable" and is_cutscene and axis in CEL_CUTSCENE_AXES:
                problems.append(f"{char_id}.{axis}: required cutscene axis cannot be exempted")
            if status == "not_applicable" and not row.get("reason"):
                problems.append(f"{char_id}.{axis}: not_applicable requires reason")
            if status == "fail":
                failures.append(f"{char_id}.{axis}")
            elif status in {"pending", "needs_evidence"}:
                pending.append(f"{char_id}.{axis}")
        extra_axes = sorted(set(axis_rows) - set(required_axes))
        if extra_axes:
            problems.append(f"{char_id}: undeclared review axes: {', '.join(extra_axes)}")

    owner = manifest.get("owner_approval")
    if not isinstance(owner, dict) or not isinstance(owner.get("approved"), bool):
        problems.append("owner_approval.approved must be explicitly true/false")
        owner = {"approved": False}
    elif owner.get("approved"):
        for field in ("reviewer", "date", "scope"):
            if not owner.get(field):
                problems.append(f"owner approval missing {field}")
        if owner.get("reviewer") == manifest.get("producer"):
            problems.append("producer cannot provide owner approval")
    else:
        pending.append("owner_approval")

    independent = manifest.get("independent_review")
    if not isinstance(independent, dict):
        problems.append("independent_review object required")
    else:
        review_status = independent.get("status")
        if review_status == "passed":
            reviewer = independent.get("reviewer")
            if not reviewer:
                problems.append("independent review reviewer missing")
            elif reviewer == manifest.get("producer"):
                problems.append("independent review cannot be performed by producer")
            _verify_ref(independent.get("report"), "independent_review.report",
                        project_root, verify_hashes, problems)
        elif review_status in {"pending", "pending_assignment", "not_requested", "needs_evidence"}:
            pending.append("independent_review")
        elif review_status in {"fail", "blocked", "revise_before_growth"}:
            failures.append("independent_review")
        else:
            problems.append(f"independent_review: invalid status {review_status!r}")

    temporal_claimed = any(
        isinstance(c, dict) and isinstance(c.get("review_axes"), dict) and
        any(isinstance(c["review_axes"].get(a), dict) and c["review_axes"][a].get("status") == "pass"
            for a in ("continuous_motion", "normal_speed_reading", "temporal_quality", "perceived_motion"))
        for c in characters)
    checkpoint = manifest.get("temporal_checkpoint")
    if temporal_claimed and checkpoint is None:
        problems.append("temporal pass requires temporal_checkpoint reference")
    if checkpoint is not None:
        _verify_ref(checkpoint, "temporal_checkpoint", project_root, True, problems)
        if isinstance(checkpoint, dict) and isinstance(checkpoint.get("path"), str):
            path = os.path.join(project_root, checkpoint["path"])
            try:
                with open(path, encoding="utf-8") as stream:
                    temporal = json.load(stream)
                if not isinstance(temporal, dict) or temporal.get("schema") != TEMPORAL_SCHEMA:
                    raise ValueError("wrong temporal schema")
                temporal_report = audit_temporal(temporal, project_root, True)
                subjects = temporal.get("subjects", {})
                if not isinstance(subjects, dict) or not isinstance(asset, dict) or not any(
                        isinstance(ref, dict) and ref.get("sha256") == asset.get("sha256")
                        for ref in subjects.values()):
                    problems.append("temporal_checkpoint: different asset SHA")
                problems.extend("temporal_checkpoint: " + p for p in temporal_report["problems"])
                failures.extend("temporal_checkpoint: " + p for p in temporal_report["failed_axes"])
                pending.extend("temporal_checkpoint: " + p for p in temporal_report["pending_axes"])
                axes = temporal.get("axes", {})
                motion = axes.get("continuous_motion") if isinstance(axes, dict) else None
                if temporal_claimed and (not isinstance(motion, dict) or motion.get("status") != "pass"):
                    problems.append("temporal pass contradicts checkpoint")
            except (OSError, ValueError) as exc:
                problems.append(f"temporal_checkpoint unreadable: {exc}")

    if problems or failures:
        status, exit_code = "fail", 1
    elif pending:
        status, exit_code = "pending", 2
    else:
        status, exit_code = "pass", 0

    report = {
        "schema": "sms_art_review_checklist_report_v1",
        "status": status,
        "exit_code": exit_code,
        "asset_id": manifest.get("asset_id"),
        "characters_reviewed": len(by_id),
        "axis_counts": axis_counts,
        "failed_axes": failures,
        "pending_axes": pending,
        "problems": problems,
        "claim_ceiling": "checklist_completeness_only; artistic_truth_requires_human_review",
    }
    if cutscene_result is not None:
        report["cutscene_cel"] = cutscene_result
        report["claim_ceiling"] = "verified_palette_samples_and_composition; artistic_truth_requires_human_review"
    return report


def _self_check():
    from pathlib import Path
    from tests.test_art_cel_cutscene import test_cel_cutscene_promotion
    from tests.test_art_temporal_review import (
        temporal_fixture, check_temporal_cases,
        test_report_contents_cannot_contradict_declared_observation,
        test_indexed_edit_boundary_preserves_non_roi_pixels_and_palette,
        test_owner_closure_preserves_perception_pending_and_checks_real_decision)
    with tempfile.TemporaryDirectory(prefix="sms_temporal_") as temporal_root:
        check_temporal_cases(temporal_fixture(Path(temporal_root)), temporal_root)
        test_report_contents_cannot_contradict_declared_observation(Path(temporal_root))
        test_indexed_edit_boundary_preserves_non_roi_pixels_and_palette(Path(temporal_root))
        test_owner_closure_preserves_perception_pending_and_checks_real_decision(Path(temporal_root))
    with tempfile.TemporaryDirectory(prefix="sms_cel_cutscene_") as cel_root:
        test_cel_cutscene_promotion(Path(cel_root))
    axes = sorted(PIXEL_SPRITE_REQUIRED_AXES) + ["hands", "equipment"]
    characters = ["alpha", "beta"]
    with tempfile.TemporaryDirectory(prefix="sms_art_review_") as root:
        for name in ("asset.png", "source.png", "ref.png", "review.json"):
            with open(os.path.join(root, name), "wb") as stream:
                stream.write(name.encode("ascii"))
        def ref(name):
            path = os.path.join(root, name)
            return {"path": name, "sha256": _file_sha(path)}
        rows = []
        for char_id in characters:
            rows.append({
                "id": char_id,
                "references": [ref("ref.png")],
                "observed_defects": [],
                "revision_notes": ["reviewed"],
                "review_axes": {axis: {"status": "pass", "note": "clear"}
                                for axis in axes},
            })
        base = {
            "schema": SCHEMA,
            "asset_id": "fixture",
            "producer": "artist",
            "asset": dict(ref("asset.png"), kind="pixel_sprite_sheet"),
            "source_evidence": ref("source.png"),
            "required_characters": characters,
            "required_axes": axes,
            "characters": rows,
            "independent_review": {"status": "passed", "reviewer": "reviewer",
                                   "report": ref("review.json")},
            "owner_approval": {"approved": True, "reviewer": "owner",
                               "date": "2026-01-01", "scope": "fixture"},
        }
        report = audit(base, root, verify_hashes=True)
        assert report["status"] == "pass", report
        assert report["exit_code"] == 0, report

        broad = json.loads(json.dumps(base))
        broad["required_axes"] = ["hands", "equipment"]
        report = audit(broad, root, verify_hashes=True)
        assert any("pixel sprite review requires explicit micro-axes" in problem
                   for problem in report["problems"]), report

        shade_flow_missing = json.loads(json.dumps(base))
        shade_flow_missing["required_axes"].remove("material_shadow_flow_coherence")
        for row in shade_flow_missing["characters"]:
            del row["review_axes"]["material_shadow_flow_coherence"]
        report = audit(shade_flow_missing, root, verify_hashes=True)
        assert any("material_shadow_flow_coherence" in problem
                   for problem in report["problems"]), report

        palette_role_missing = json.loads(json.dumps(base))
        palette_role_missing["required_axes"].remove("semantic_palette_role_confinement")
        for row in palette_role_missing["characters"]:
            del row["review_axes"]["semantic_palette_role_confinement"]
        report = audit(palette_role_missing, root, verify_hashes=True)
        assert any("semantic_palette_role_confinement" in problem
                   for problem in report["problems"]), report

        unknown_kind = json.loads(json.dumps(base))
        unknown_kind["asset"]["kind"] = "pixel_sprite_roster_baord"
        report = audit(unknown_kind, root, verify_hashes=True)
        assert any("unsupported pixel sprite kind" in problem
                   for problem in report["problems"]), report

        concept = json.loads(json.dumps(base))
        concept["asset"]["kind"] = "character_concept_model_sheet"
        concept_axes = sorted(CONCEPT_SHEET_REQUIRED_AXES) + ["identity"]
        concept["required_axes"] = concept_axes
        for row in concept["characters"]:
            row["review_axes"] = {
                axis: {"status": "pending", "note": "awaiting visual review"}
                for axis in concept_axes
            }
        report = audit(concept, root, verify_hashes=True)
        assert report["status"] == "pending" and not report["problems"], report

        concept_missing = json.loads(json.dumps(concept))
        concept_missing["required_axes"].remove("pose_anatomy_and_joint_continuity")
        for row in concept_missing["characters"]:
            del row["review_axes"]["pose_anatomy_and_joint_continuity"]
        report = audit(concept_missing, root, verify_hashes=True)
        assert any("concept model sheet review requires explicit axes" in problem
                   for problem in report["problems"]), report

        layout_missing = json.loads(json.dumps(concept))
        layout_missing["required_axes"].remove("document_and_layout")
        for row in layout_missing["characters"]:
            del row["review_axes"]["document_and_layout"]
        report = audit(layout_missing, root, verify_hashes=True)
        assert any("document_and_layout" in problem for problem in report["problems"]), report

        layout_exempt = json.loads(json.dumps(concept))
        for row in layout_exempt["characters"]:
            row["review_axes"]["document_and_layout"] = {
                "status": "not_applicable", "note": "fixture", "reason": "raw has no cards"}
        report = audit(layout_exempt, root, verify_hashes=True)
        assert any("layout cannot be exempted" in problem for problem in report["problems"]), report

        waiting = json.loads(json.dumps(base))
        waiting["owner_approval"]["approved"] = False
        report = audit(waiting, root, verify_hashes=True)
        assert report["status"] == "pending" and report["exit_code"] == 2, report

        failed = json.loads(json.dumps(base))
        failed["characters"][0]["review_axes"]["hands"] = {
            "status": "fail", "note": "grip is unclear"}
        report = audit(failed, root, verify_hashes=True)
        assert report["status"] == "fail" and report["exit_code"] == 1, report

        incomplete = json.loads(json.dumps(base))
        del incomplete["characters"][1]["review_axes"]["equipment"]
        report = audit(incomplete, root, verify_hashes=True)
        assert report["status"] == "fail" and report["problems"], report

        stale = json.loads(json.dumps(base))
        stale["asset"]["sha256"] = "0" * 64
        report = audit(stale, root, verify_hashes=True)
        assert any("sha256 mismatch" in problem for problem in report["problems"]), report

    print("[SELF-CHECK OK] audit_art_review_checklist "
          "(eixos conceituais, fluxo sombra/material obrigatório, cobertura, "
          "composição cel, revisão independente, fail/pending e hashes)")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", help="review checklist JSON")
    parser.add_argument("--project-root", default=".",
                        help="root for relative artifact/reference paths")
    parser.add_argument("--verify-hashes", action="store_true",
                        help="verify candidate, evidence and source-reference SHA-256")
    parser.add_argument("--require-cel-cutscene", action="store_true",
                        help="require the measured cel cutscene profile for promotion")
    parser.add_argument("--json", help="optional output report path")
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()

    if args.self_check:
        return _self_check()
    if not args.manifest:
        parser.error("--manifest is required unless --self-check is used")
    try:
        with open(args.manifest, encoding="utf-8") as stream:
            manifest = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[FAIL] cannot load manifest: {exc}", file=sys.stderr)
        return 1
    report = audit(manifest, args.project_root, args.verify_hashes,
                   require_cel_cutscene=args.require_cel_cutscene)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if report["status"] == "pass":
        print("[PASS] review declarations consistent within stated scope; not artistic certification")
    elif report["status"] == "pending":
        print("[PENDING] checklist blocks promotion until review axes and owner approval close")
    else:
        print("[FAIL] invalid checklist or failed artistic axes block promotion")
    return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
