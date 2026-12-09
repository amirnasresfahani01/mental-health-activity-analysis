"""Render coefficient ranges from reviewed artificial CI evidence."""
import json
from pathlib import Path
from math import floor

ROOT = Path(__file__).resolve().parents[1]


def render():
    data = json.loads((ROOT / "docs/verified-coefficient-stability.json").read_text(encoding="utf-8"))
    if data["synthetic"] is not True:
        raise ValueError("Synthetic snapshot required")
    rows = data["measurements"][0]["coefficients"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="360" viewBox="0 0 880 360" role="img">',
             '<title>Synthetic standardized coefficient stability</title>',
             '<rect width="880" height="360" fill="white"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="30" y="35" font-size="24" font-weight="bold">Synthetic ML | coefficient stability</text>',
             '<text x="30" y="59" font-size="13">Five training folds; observed ranges, not confidence intervals</text>']
    for i in range(8):
        x = 190+80*i
        parts.extend([f'<path d="M{x} 90 V260" stroke="#64748b" stroke-opacity="{0.7 if i == 1 else 0.18}" fill="none"/>',
                      f'<text x="{x}" y="279" text-anchor="middle" font-size="12">{(i-1)/10:.1f}</text>'])
    for i, row in enumerate(rows):
        y = 130+85*i
        lo, mid, hi = (270+floor(800*row[k]+.5) for k in ("minimum", "mean", "maximum"))
        parts.extend([f'<text x="30" y="{y+4}" font-size="14">{row["feature"]}</text>',
                      f'<path d="M{lo} {y} H{hi} M{lo} {y-8} V{y+8} M{hi} {y-8} V{y+8}" stroke="#176b87" stroke-width="3" fill="none"/>',
                      f'<circle cx="{mid}" cy="{y}" r="6" fill="#176b87"/>',
                      f'<text x="{mid}" y="{y-15}" text-anchor="middle" font-size="13">{row["mean"]:.4f}</text>',
                      f'<text x="30" y="{y+24}" font-size="12">Positive: {row["positive_folds"]}/{row["retained_folds"]}</text>'])
    parts.extend(['<text x="470" y="305" text-anchor="middle" font-size="13">Standardized log-odds slope</text>',
                  '<text x="30" y="340" font-size="12">Source: CI run 48410318813 | artificial vectors only | no clinical inference</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    (ROOT / "docs/assets/verified-coefficient-stability.svg").write_text(render(), encoding="utf-8", newline="\n")
