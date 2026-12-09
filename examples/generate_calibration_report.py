"""Render calibration from the reviewed synthetic CI snapshot."""
import json
from pathlib import Path
from math import floor

ROOT = Path(__file__).resolve().parents[1]


def render():
    data = json.loads((ROOT / "docs/verified-synthetic-ml.json").read_text(encoding="utf-8"))
    if data["synthetic"] is not True:
        raise ValueError("Synthetic snapshot required")
    bins = data["measurements"][0]["result"]["logistic_probability"]["calibration"]
    total = sum(b["count"] for b in bins)
    if total != data["participants"]:
        raise ValueError("Inconsistent counts")
    ece = sum(b["count"] * abs(b["mean_probability"] - b["observed_fraction"])
              for b in bins if b["count"]) / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="520" viewBox="0 0 760 520" role="img">',
             '<title>Synthetic calibration reliability diagram</title>',
             '<rect width="760" height="520" fill="white"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="32" y="34" font-size="24" font-weight="bold">Synthetic ML | calibration</text>',
             f'<text x="32" y="60" font-size="14">80 artificial vectors; five bins; ECE {100*ece:.2f} percentage points</text>']
    for i in range(6):
        x, y = 90 + 70*i, 430 - 70*i
        parts.extend([f'<path d="M{x} 80 V430 M90 {y} H440" stroke="#e2e8f0" fill="none"/>',
                      f'<text x="{x}" y="450" text-anchor="middle" font-size="12">{20*i}%</text>',
                      f'<text x="80" y="{y+4}" text-anchor="end" font-size="12">{20*i}%</text>'])
    parts.extend(['<path d="M90 80 V430 H440" stroke="#142b42" fill="none"/>',
                  '<path d="M90 430 L440 80" stroke="#64748b" stroke-dasharray="6 4" fill="none"/>',
                  '<text x="265" y="475" text-anchor="middle" font-size="13">Mean predicted probability</text>',
                  '<text x="25" y="255" transform="rotate(-90 25 255)" text-anchor="middle" font-size="13">Observed positive fraction</text>',
                  '<text x="490" y="105" font-size="15" font-weight="bold">Nonempty bins</text>'])
    for i, b in enumerate(bins):
        if not b["count"]:
            continue
        x = 90 + floor(350*b["mean_probability"]+.5)
        y = 430 - floor(350*b["observed_fraction"]+.5)
        parts.extend([f'<circle cx="{x}" cy="{y}" r="7" fill="#176b87" stroke="white" stroke-width="1"/>',
                      f'<text x="{x+10}" y="{y-10}" font-size="12">n={b["count"]}</text>',
                      f'<text x="490" y="{115+i*42}" font-size="13">{20*i}-{20*(i+1)}%: n={b["count"]}</text>'])
    parts.extend(['<text x="490" y="365" font-size="13">Two empty bins omitted.</text>',
                  '<text x="490" y="390" font-size="13">Descriptive, not clinical validation.</text>',
                  '<text x="32" y="505" font-size="12">Source: CI run 48381341191 | fixed synthetic snapshot</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (ROOT / "docs/assets/synthetic-calibration.svg").write_text(render(), encoding="utf-8", newline="\n")
