"""Render the reviewed synthetic benchmark snapshot, without rerunning it."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render():
    data = json.loads((ROOT / "docs/verified-feature-benchmark.json").read_text(encoding="utf-8"))
    reports = [item["report"] for item in data["measurements"]]
    if not all(r["synthetic"] and r["exact_feature_parity"] for r in reports):
        raise ValueError("Expected verified synthetic parity")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="490" viewBox="0 0 960 490" role="img">',
             '<title>Measured single-pass feature extraction performance</title>',
             '<rect width="960" height="490" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="40" y="40" font-size="26" font-weight="bold">Single-pass feature extraction | measured performance</text>',
             f'<text x="40" y="68" font-size="14">{reports[0]["rows"]:,} synthetic rows; median of three repeats; exact 15-field parity</text>',
             '<rect x="40" y="87" width="14" height="14" fill="#64748b"/><text x="62" y="99" font-size="13">Five-pass reference</text>',
             '<rect x="250" y="87" width="14" height="14" fill="#176b87"/><text x="272" y="99" font-size="13">Single-pass adapter</text>']
    scale = max(r["results"]["reference"]["median_seconds"] for r in reports)
    for i, r in enumerate(reports):
        y = 132 + i * 145
        a, b = r["results"]["reference"], r["results"]["single_pass"]
        parts.append(f'<text x="40" y="{y}" font-size="19" font-weight="bold">{r["platform"]} | {r["speedup"]:.2f}x faster</text>')
        for j, (m, color) in enumerate(((a, "#64748b"), (b, "#176b87"))):
            yy = y+14+j*34
            w = round(m["median_seconds"]/scale*530)
            parts.append(f'<rect x="40" y="{yy}" width="{w}" height="22" rx="3" fill="{color}"/>')
            parts.append(f'<text x="{48+w}" y="{yy+16}" font-size="14">{m["median_seconds"]*1000:.1f} ms</text>')
        parts.append(f'<text x="680" y="{y+25}" font-size="15">{b["rows_per_second"]:,.0f} rows/s</text>')
        parts.append(f'<text x="680" y="{y+49}" font-size="14">Traced peak: +{b["peak_traced_bytes"]-a["peak_traced_bytes"]:,} B</text>')
    parts.extend(['<text x="40" y="441" font-size="13">Memory is tracemalloc peak, not total process RSS. Different CI runners; not an OS comparison.</text>',
                  f'<text x="40" y="466" font-size="13">Source: GitHub Actions run {data["run_id"]} | synthetic only; no human recordings</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "docs/assets/verified-feature-performance.svg"
    expected = render()
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Performance figure is stale.\n")
        print("Performance figure matches recorded benchmark.")
    else:
        path.write_text(expected, encoding="utf-8", newline="\n")
