"""Deterministic SVG for verified artificial bootstrap intervals."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def render(snapshot):
    rows = snapshot["ubuntu"]["intervals"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 340" role="img" aria-labelledby="title desc">',
             '<title id="title">Conditional synthetic bootstrap intervals</title>',
             '<desc id="desc">Nominal 95 percent intervals for AUC, AP and Brier; artificial data only.</desc>',
             '<rect width="760" height="340" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#172b42">',
             '<text x="30" y="35" font-size="21" font-weight="bold">Conditional bootstrap intervals</text>',
             '<text x="30" y="59" font-size="13">Artificial data only | 2,000 resamples | Fixed OOF predictions</text>']
    for i in range(6):
        x = 200 + i * 100
        parts.append(f'<path d="M{x} 80 V255" stroke="#dce4ec"/>')
        parts.append(f'<text x="{x}" y="274" text-anchor="middle" font-size="12">{i/5:.1f}</text>')
    for i, (row, label, ref) in enumerate(zip(rows, ("ROC AUC", "Average precision", "Brier score"), (.5, .5, .25), strict=True)):
        y = 110 + i * 60
        lo, point, hi = (200 + 500 * row[k] for k in ("lower", "estimate", "upper"))
        baseline = 200 + 500 * ref
        parts.append(f'<text x="185" y="{y+4}" text-anchor="end" font-size="14">{label}</text>')
        parts.append(f'<path d="M{baseline:.2f} {y-20} V{y+20}" stroke="#b94b32" stroke-width="2" stroke-dasharray="4 3"/>')
        parts.append(f'<path d="M{lo:.2f} {y} H{hi:.2f} M{lo:.2f} {y-6} v12 M{hi:.2f} {y-6} v12" stroke="#477cae" stroke-width="3"/>')
        parts.append(f'<circle cx="{point:.2f}" cy="{y}" r="5" fill="#477cae"/>')
    parts.extend(['<text x="200" y="310" font-size="12" fill="#477cae">Point and nominal 95% interval</text>',
                  '<text x="480" y="310" font-size="12" fill="#b94b32">Dashed: reference</text>', '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    snapshot = json.loads((DOCS / "verified-participant-bootstrap.json").read_text(encoding="utf-8"))
    (DOCS / "assets/verified-participant-bootstrap.svg").write_bytes(render(snapshot).encode("utf-8"))
