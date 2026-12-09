"""Render reviewed synthetic split-sensitivity evidence."""
import json
from pathlib import Path
from math import floor

ROOT = Path(__file__).resolve().parents[1]
PANELS = (("accuracy", "Accuracy", .5, 65, 110),
          ("roc_auc", "ROC AUC", .5, 505, 110),
          ("average_precision", "Average precision", .5, 65, 340),
          ("brier_score", "Brier score (lower better)", .25, 505, 340))


def render():
    data = json.loads((ROOT / "docs/verified-seed-sensitivity.json").read_text(encoding="utf-8"))
    if data["synthetic"] is not True:
        raise ValueError("Synthetic snapshot required")
    runs = data["measurements"][0]["result"]["runs"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="590" viewBox="0 0 900 590" role="img">',
             '<title>Synthetic split sensitivity across ten seeds</title>',
             '<rect width="900" height="590" fill="white"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="30" y="35" font-size="24" font-weight="bold">Synthetic ML | split sensitivity</text>',
             '<text x="30" y="60" font-size="13">Ten seeds; five folds each; same 80 artificial participants</text>']
    for key, title, baseline, left, top in PANELS:
        parts.append(f'<text x="{left}" y="{top-15}" font-size="16" font-weight="bold">{title}</text>')
        for i in range(5):
            y = top+40*i
            parts.extend([f'<path d="M{left} {y} H{left+324}" stroke="#e2e8f0" fill="none"/>',
                          f'<text x="{left-8}" y="{y+4}" text-anchor="end" font-size="11">{1-i/4:.2f}</text>'])
        y = top+160-floor(160*baseline+.5)
        parts.append(f'<path d="M{left} {y} H{left+324}" stroke="#64748b" stroke-dasharray="5 4" fill="none"/>')
        coords = []
        for i, row in enumerate(runs):
            x = left+36*i
            y = top+160-floor(160*row[key]+.5)
            coords.append(f"{x},{y}")
            parts.append(f'<text x="{x}" y="{top+178}" text-anchor="middle" font-size="10">{row["seed"]}</text>')
        parts.append(f'<polyline points="{" ".join(coords)}" fill="none" stroke="#176b87" stroke-width="2.5"/>')
    parts.extend(['<text x="30" y="558" font-size="12">Solid: logistic; dashed: reference; all axes 0 to 1; horizontal labels are seeds.</text>',
                  '<text x="30" y="578" font-size="12">Source: CI run 48417997936 | synthetic only | no clinical inference</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    (ROOT / "docs/assets/verified-seed-sensitivity.svg").write_text(render(), encoding="utf-8", newline="\n")
