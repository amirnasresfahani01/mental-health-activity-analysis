"""Render the verified artificial null snapshot as a deterministic SVG."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def render(result):
    values = result["null_auc"]
    counts = [0] * 10
    for value in values:
        counts[min(9, int(value * 10))] += 1
    maximum = max(counts)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 420" role="img" aria-labelledby="title desc">',
             '<title id="title">Synthetic label permutation null distribution</title>',
             '<desc id="desc">199 artificial label permutations, observed AUC 0.613125, p-value 0.07.</desc>',
             '<rect width="720" height="420" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#172b42">',
             '<text x="48" y="38" font-size="22" font-weight="bold">Synthetic label permutation</text>',
             '<text x="48" y="64" font-size="14">199 permutations | Artificial data only | p = 0.07</text>']
    for tick in range(0, maximum + 10, 10):
        y = 330 - tick * 240 / 80
        parts.append(f'<path d="M64 {y:.2f} H664" stroke="#dce4ec"/>')
        parts.append(f'<text x="54" y="{y+4:.2f}" text-anchor="end" font-size="12">{tick}</text>')
    for i, count in enumerate(counts):
        h = count * 240 / 80
        parts.append(f'<rect x="{65+60*i}" y="{330-h:.2f}" width="58" height="{h:.2f}" fill="#477cae"/>')
        if count:
            parts.append(f'<text x="{94+60*i}" y="{323-h:.2f}" text-anchor="middle" font-size="12">{count}</text>')
    x = 64 + 600 * result["observed_auc"]
    parts.append(f'<path d="M{x:.2f} 86 V330" stroke="#b94b32" stroke-width="2" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{x+8:.2f}" y="84" font-size="12" fill="#b94b32">Observed AUC</text>')
    for i in range(6):
        parts.append(f'<text x="{64+120*i}" y="350" text-anchor="middle" font-size="12">{i/5:.1f}</text>')
    parts.extend(['<text x="364" y="380" text-anchor="middle" font-size="14">ROC AUC</text>', '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    result = json.loads((DOCS / "verified-label-permutation.json").read_text(encoding="utf-8"))
    (DOCS / "assets/verified-label-permutation.svg").write_bytes(render(result).encode("utf-8"))
