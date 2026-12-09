"""Render reviewed synthetic permutation and coefficient summaries."""
import json
from pathlib import Path
from math import floor

ROOT = Path(__file__).resolve().parents[1]


def render():
    data = json.loads((ROOT / "docs/verified-permutation-importance.json").read_text(encoding="utf-8"))
    if data["synthetic"] is not True:
        raise ValueError("Synthetic snapshot required")
    report = data["measurements"][0]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="400" viewBox="0 0 900 400" role="img">',
             '<title>Synthetic model reliance and coefficient stability</title>',
             '<rect width="900" height="400" fill="white"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="30" y="36" font-size="24" font-weight="bold">Synthetic ML | two interpretability diagnostics</text>',
             '<text x="30" y="61" font-size="13">Five folds; 100 held-out permutations per feature; ranges are not confidence intervals</text>']
    for left, key, field, scale, label, ticks in (
        (205, "coefficients", "mean", 300, "Standardized slope", (-1, 0, 1, 2, 3, 4, 5, 6)),
        (650, "permutation", "mean_brier_increase", 1200, "Brier score increase", (-6, -3, 0, 3, 6, 9, 12))):
        divisor = 10 if key == "coefficients" else 100
        parts.append(f'<text x="{left-100}" y="98" font-size="16" font-weight="bold">{label}</text>')
        for tick in ticks:
            x = left+floor(scale*tick/divisor+.5)
            parts.extend([f'<path d="M{x} 115 V295" stroke="#64748b" stroke-opacity="{0.7 if tick == 0 else 0.18}" fill="none"/>',
                          f'<text x="{x}" y="315" text-anchor="middle" font-size="11">{tick/divisor:.2f}</text>'])
        for i, row in enumerate(report[key]):
            y = 160+95*i
            lo, mid, hi = (left+floor(scale*row[k]+.5) for k in ("minimum", field, "maximum"))
            parts.extend([f'<path d="M{lo} {y} H{hi} M{lo} {y-7} V{y+7} M{hi} {y-7} V{y+7}" stroke="#176b87" stroke-width="3" fill="none"/>',
                          f'<circle cx="{mid}" cy="{y}" r="6" fill="#176b87"/>',
                          f'<text x="{mid}" y="{y-15}" text-anchor="middle" font-size="13">{row[field]:.4f}</text>'])
    parts.extend(['<text x="20" y="164" font-size="13">Mean activity</text>',
                  '<text x="20" y="259" font-size="13">Zero fraction</text>',
                  '<text x="30" y="351" font-size="13">Dots: means; whiskers: observed minimum and maximum. Negative changes retained.</text>',
                  '<text x="30" y="380" font-size="12">Source: CI run 48415325028 | artificial vectors only | no clinical inference</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    (ROOT / "docs/assets/verified-permutation-importance.svg").write_text(render(), encoding="utf-8", newline="\n")
