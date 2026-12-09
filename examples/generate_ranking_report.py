"""Render reviewed synthetic ranking coordinates without model refitting."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pixel(n, d):
    return (600*n+d)//(2*d)


def render():
    data = json.loads((ROOT / "docs/verified-ranking-curves.json").read_text(encoding="utf-8"))
    if data["synthetic"] is not True:
        raise ValueError("Synthetic snapshot required")
    r = data["measurements"][0]
    c = r["curves"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="460" viewBox="0 0 880 460" role="img">',
             '<title>Verified synthetic ROC and precision-recall curves</title>',
             '<rect width="880" height="460" fill="white"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="30" y="34" font-size="24" font-weight="bold">Synthetic ML | ranking curves</text>',
             '<text x="30" y="57" font-size="13">80 artificial vectors; pooled five-fold evaluation; not clinical evidence</text>']
    for left, label, xlabel, ylabel in ((65, f"ROC AUC {r['roc_auc']:.4f}", "False positive rate", "True positive rate"),
                                      (505, f"Average precision {r['average_precision']:.4f}", "Recall", "Precision")):
        parts.append(f'<text x="{left}" y="87" font-size="17" font-weight="bold">{label}</text>')
        for i in range(5):
            x, y = left+75*i, 400-75*i
            parts.extend([f'<path d="M{x} 100 V400 M{left} {y} H{left+300}" stroke="#e2e8f0" fill="none"/>',
                          f'<text x="{x}" y="417" text-anchor="middle" font-size="11">{25*i}%</text>',
                          f'<text x="{left-8}" y="{y+4}" text-anchor="end" font-size="11">{25*i}%</text>'])
        parts.extend([f'<path d="M{left} 100 V400 H{left+300}" stroke="#142b42" fill="none"/>',
                      f'<text x="{left+150}" y="437" text-anchor="middle" font-size="12">{xlabel}</text>',
                      f'<text x="{left-48}" y="250" transform="rotate(-90 {left-48} 250)" text-anchor="middle" font-size="12">{ylabel}</text>'])
    parts.extend(['<path d="M65 400 L365 100 M505 250 H805" stroke="#64748b" stroke-dasharray="5 4" fill="none"/>'])
    roc, pr = [], []
    for p in c["points"]:
        f, t = p["false_positive"], p["true_positive"]
        roc.append(f"{65+pixel(f,c['negatives'])},{400-pixel(t,c['positives'])}")
        pr.append(f"{505+pixel(t,c['positives'])},{400-pixel(t,f+t) if f+t else 100}")
    for points in (roc, pr):
        parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="#176b87" stroke-width="2.5" stroke-linejoin="round"/>')
    parts.extend(['<text x="30" y="453" font-size="11">Source: CI run 48406646054; dashed lines: chance ROC / prevalence PR</text>', '</g>', '</svg>'])
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    (ROOT / "docs/assets/verified-ranking-curves.svg").write_text(render(), encoding="utf-8", newline="\n")
