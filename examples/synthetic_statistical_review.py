"""Fixed artificial workflow; no paths, human inputs, or clinical labels."""
from dataclasses import asdict

from src.contrast_sensitivity import leave_one_participant_out
from src.diagnosis_feasibility import assess_diagnosis_contrast
from src.exact_contrast import exact_mean_contrast
from src.metadata_audit import FieldPolicy
from src.multiplicity import holm_adjust


def run_demo():
    """Screen a fabricated cohort before evaluating a fixed feature family."""
    a = tuple(f"fake-a-{i}" for i in range(3))
    b = tuple(f"fake-b-{i}" for i in range(3))
    control = "fake-control"
    membership = {key: "condition" for key in (*a, *b)}
    membership[control] = "control"
    rows = ([{"number": key, "afftype": "X"} for key in a]
            + [{"number": key, "afftype": "Y"} for key in b]
            + [{"number": control, "afftype": "P"}])
    options = dict(
        membership=membership, eligible_condition_ids=frozenset((*a, *b)),
        policy=FieldPolicy(frozenset({"X", "Y"}), frozenset({""})),
        control_placeholders=frozenset({"P"}), target_codes=("X", "Y"),
    )
    screen = assess_diagnosis_contrast(rows, **options, minimum_per_target=3)
    blocked = assess_diagnosis_contrast(rows, **options, minimum_per_target=4)
    if not screen["passes_screening"] or blocked["passes_screening"]:
        raise RuntimeError("Unexpected synthetic screening decision")
    # Same six invented people; a fixed three-feature family.
    family = (
        ("Influential point", (0, 0, 9), (2, 2, 2)),
        ("Separated groups", (0, 1, 2), (6, 7, 8)),
        ("Constant feature", (3, 3, 3), (3, 3, 3)),
    )
    results = []
    for name, av, bv in family:
        group_a = tuple(zip(a, av, strict=True))
        group_b = tuple(zip(b, bv, strict=True))
        exact = exact_mean_contrast(group_a, group_b)
        sensitivity = leave_one_participant_out(group_a, group_b)
        if exact.mean_difference != sensitivity.mean_difference:
            raise RuntimeError("Synthetic contrast implementations disagree")
        results.append({"feature": name, "exact": asdict(exact),
                        "sensitivity": asdict(sensitivity)})
    adjusted = holm_adjust(row["exact"]["p_value"] for row in results)
    for row, value in zip(results, adjusted, strict=True):
        row["holm_p"] = value
    return {
        "data_kind": "synthetic_only",
        "screen": screen,
        "blocked_screen": blocked,
        "features": results,
        "publication_authorized_for_human_data": False,
    }


def render():
    """Render a deterministic SVG using only computed synthetic results."""
    rows = run_demo()["features"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="760" height="340" viewBox="0 0 760 340" role="img" aria-labelledby="title desc">',
        '<title id="title">Synthetic statistical sensitivity</title>',
        '<desc id="desc">Full contrasts, leave-one-person-out ranges, and raw and Holm adjusted p-values for three fabricated features.</desc>',
        '<rect width="760" height="340" rx="12" fill="#ffffff"/>',
        '<g font-family="sans-serif" fill="#172b42">',
        '<text x="24" y="32" font-size="21" font-weight="bold">Synthetic statistical review</text>',
        '<text x="24" y="54" font-size="12">Six invented participants | deletion ranges are not confidence intervals</text>',
        '<text x="24" y="92" font-size="12">Feature</text>',
        '<text x="190" y="92" font-size="12">Contrast (A minus B)</text>',
        '<text x="548" y="92" font-size="12">Raw p</text>',
        '<text x="642" y="92" font-size="12">Holm p</text>',
        '<path d="M400 102 V275" stroke="#a9b5c5" stroke-dasharray="4 4"/>',
    ]
    for i, row in enumerate(rows):
        y = 130 + i * 58
        s = row["sensitivity"]
        low = 400 + 30 * s["minimum_deleted_difference"]
        high = 400 + 30 * s["maximum_deleted_difference"]
        point = 400 + 30 * s["mean_difference"]
        out.extend([
            f'<text x="24" y="{y+4}" font-size="13">{row["feature"]}</text>',
            f'<line x1="{low:g}" x2="{high:g}" y1="{y}" y2="{y}" stroke="#537fae" stroke-width="5" stroke-linecap="round"/>',
            f'<circle cx="{point:g}" cy="{y}" r="5" fill="#172b42"/>',
            f'<text x="190" y="{y+19}" font-size="11">Range {s["minimum_deleted_difference"]:g} to {s["maximum_deleted_difference"]:g}; full {s["mean_difference"]:g}</text>',
            f'<text x="548" y="{y+4}" font-size="13">{row["exact"]["p_value"]:.2f}</text>',
            f'<text x="642" y="{y+4}" font-size="13">{row["holm_p"]:.2f}</text>',
        ])
    out += [
        '<text x="24" y="304" font-size="12">Dot: full mean difference. Line: single-participant deletion range.</text>',
        '<text x="24" y="322" font-size="12">Synthetic reference only; no human-data inference or diagnostic validity.</text>',
        '</g>', '</svg>',
    ]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify committed synthetic SVG")
    args = parser.parse_args()
    if args.check:
        path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-statistical-review.svg"
        if path.read_text(encoding="utf-8") != render():
            raise SystemExit("Synthetic SVG differs from computed output")
    else:
        print(json.dumps(run_demo(), indent=2, allow_nan=False))
