"""Deterministic four-panel SVG for verified artificial stress experiments."""
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"


def render(snapshot):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 650" role="img" aria-labelledby="title desc">',
             '<title id="title">Synthetic model robustness</title>',
             '<desc id="desc">Missingness and noise stress profiles; artificial data only.</desc>',
             '<rect width="960" height="650" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#172b42">',
             '<text x="40" y="35" font-size="24" font-weight="bold">Synthetic model robustness</text>',
             '<text x="40" y="60" font-size="14">80 artificial participants | Fixed fold models | Descriptive means</text>']
    for col, (kind, key, field, xmax, label) in enumerate((
            ("missingness", "missingness_stress", "fraction", 1, "Missing fraction"),
            ("noise", "feature_noise", "amplitude", 2, "Noise amplitude"))):
        rows = snapshot[kind]["ubuntu"][key]
        left = 80 + col * 460
        for panel, (title, low, high, metrics, ref) in enumerate((
                ("Discrimination", .4, .7, ("roc_auc", "average_precision"), .5),
                ("Probability error", .2, .28, ("brier_score",), .25))):
            top = 105 + panel * 255
            def x(value):
                return left + 350 * value / xmax
            def y(value):
                return top + 175 * (high-value)/(high-low)
            parts.append(f'<text x="{left}" y="{top-12}" font-size="16" font-weight="bold">{label}: {title}</text>')
            for tick in range(5):
                value = low + (high-low)*tick/4
                yy = y(value)
                parts.append(f'<path d="M{left} {yy:.2f} h350" stroke="#dce4ec"/>')
                parts.append(f'<text x="{left-8}" y="{yy+4:.2f}" text-anchor="end" font-size="11">{value:.3f}</text>')
            parts.append(f'<path d="M{left} {y(ref):.2f} h350" stroke="#9a5b18" stroke-dasharray="5 4"/>')
            for metric, color in zip(metrics, ("#316fa5", "#168375")):
                points = " ".join(f'{x(row[field]):.2f},{y(row[metric]):.2f}' for row in rows)
                parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5"/>')
                for row in rows:
                    parts.append(f'<circle cx="{x(row[field]):.2f}" cy="{y(row[metric]):.2f}" r="3.5" fill="{color}"/>')
            for row in rows:
                value = row[field]
                parts.append(f'<text x="{x(value):.2f}" y="{top+194}" text-anchor="middle" font-size="11">{value:g}</text>')
    parts.extend(['<text x="80" y="625" font-size="13" fill="#316fa5">Blue: AUC / Brier (bottom)</text>',
                  '<text x="350" y="625" font-size="13" fill="#168375">Green: AP</text>',
                  '<text x="550" y="625" font-size="13" fill="#9a5b18">Dashed: reference</text>', '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    snapshot = json.loads((DOCS / "verified-model-robustness.json").read_text(encoding="utf-8"))
    (DOCS / "assets/verified-model-robustness.svg").write_bytes(render(snapshot).encode("utf-8"))
