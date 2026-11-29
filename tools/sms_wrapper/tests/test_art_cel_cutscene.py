"""Regression for promotion of authored cel cutscenes."""

from copy import deepcopy
from hashlib import sha256

from PIL import Image

from audit_art_review_checklist import CEL_CUTSCENE_AXES, CEL_CUTSCENE_KIND, SCHEMA, audit


def cel_cutscene_fixture(root):
    black = (0, 0, 0, 255)
    gold = (255, 170, 0, 255)
    background = Image.new("RGBA", (8, 8), black)
    actor = Image.new("RGBA", (4, 4))
    actor.paste(gold, (1, 1, 3, 3))
    composite = background.copy()
    composite.alpha_composite(actor, (2, 2))
    for name, png in (("background", background), ("actor", actor), ("composition", composite)):
        png.save(root / (name + ".png"))
    noisy = composite.copy()
    noisy.putpixel((1, 1), gold)
    noisy.save(root / "before.png")
    (root / "plan.txt").write_text("Declare gold as the shell light. Keep the jaw in sprites.")

    def ref(name):
        return {"path": name, "sha256": sha256((root / name).read_bytes()).hexdigest()}

    plan = ref("plan.txt")
    return {
        "schema": SCHEMA,
        "asset_id": "curation_fixture",
        "asset": {**ref("composition.png"), "kind": CEL_CUTSCENE_KIND},
        "producer": "builder",
        "source_evidence": plan,
        "required_characters": ["shot"],
        "required_axes": sorted(CEL_CUTSCENE_AXES),
        "characters": [{
            "id": "shot",
            "references": [plan],
            "observed_defects": [],
            "revision_notes": ["Fixture sequence."],
            "review_axes": {
                axis: {"status": "pass", "note": "Fixture inspected."}
                for axis in CEL_CUTSCENE_AXES
            },
        }],
        "independent_review": {"status": "passed", "reviewer": "reviewer", "report": plan},
        "owner_approval": {"approved": True, "reviewer": "owner",
                           "date": "2026-11-29", "scope": "Test fixture only."},
        "cutscene_cel": {
            "mode": "grain_correction",
            "authorship_plan": plan,
            "motion_plan": plan,
            "p0": [0],
            "p1_opaque": [11],
            "background": ref("background.png"),
            "foreground": [{"id": "actor", "origin": [2, 2], "plane": "sprite", **ref("actor.png")}],
            "flat_samples": [
                {"layer": "background", "material": "stone shade", "box": [0, 0, 8, 8], "cram": 0},
                {"layer": "actor", "material": "shell light", "box": [1, 1, 3, 3], "cram": 11},
            ],
            "comparison": {"before": ref("before.png"), "box": [0, 0, 8, 8]},
        },
    }


def test_cel_cutscene_promotion(tmp_path):
    manifest = cel_cutscene_fixture(tmp_path)
    report = audit(manifest, tmp_path, require_cel_cutscene=True)
    assert report["status"] == "pass", report
    assert report["cutscene_cel"]["isolated_pixels"] == {"before": 1, "after": 0}

    def reject(change, problem):
        candidate = deepcopy(manifest)
        change(candidate)
        failed = audit(candidate, tmp_path, require_cel_cutscene=True)
        assert failed["status"] == "fail", failed
        assert any(problem in error for error in failed["problems"]), failed

    reject(lambda m: m["asset"].update(kind="concept"), "for cutscene curation")
    reject(lambda m: m["cutscene_cel"].pop("motion_plan"), "motion_plan")
    reject(lambda m: m["cutscene_cel"].pop("comparison"), "comparison")
    reject(lambda m: m["cutscene_cel"]["foreground"][0].update(origin=[0, 0]),
           "differs from the registered PNG composition")
    reject(lambda m: m["cutscene_cel"]["flat_samples"][1].update(box=[0, 0, 3, 3]),
           "not a solid planned color")
    reject(lambda m: m["cutscene_cel"].update(p1_opaque=[0]), "outside planned CRAM")
    reject(lambda m: m["cutscene_cel"]["background"].update(sha256="0" * 64), "sha256 mismatch")
    reject(lambda m: m["characters"][0]["review_axes"]["layered_motion"].update(
        status="not_applicable", reason="fixture"), "cannot be exempted")
    manifest["characters"][0]["review_axes"]["layered_motion"]["status"] = "pending"
    report = audit(manifest, tmp_path, require_cel_cutscene=True)
    assert report["status"] == "pending", report
