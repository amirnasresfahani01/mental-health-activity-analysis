"""Render deterministic synthetic activity SVG from the verified feature demo."""
from pathlib import Path
from xml.sax.saxutils import escape
from examples.visual_gallery_check import run_demo


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="570" viewBox="0 0 960 570" role="img">',
             '<title>Synthetic activity profiles</title>',
             '<rect width="960" height="570" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="48" y="46" font-size="26" font-weight="bold">Rest-activity patterns | synthetic verification</text>',
             '<text x="48" y="75" font-size="15">Three complete days per fixture; invented counts, not clinical evidence</text>']
    for i, (name, r) in enumerate(run_demo().items()):
        y = 108 + i * 210
        a, s = r["amplitude"], r["stability"]
        parts.append(f'<text x="48" y="{y}" font-size="18" font-weight="bold">{escape(name)}</text>')
        for v in (0, 100, 200):
            parts.append(f'<path d="M75 {y+125-v//2} H690" stroke="#dbe4ed"/>')
            parts.append(f'<text x="65" y="{y+129-v//2}" font-size="12" text-anchor="end">{v}</text>')
        points = " ".join(f"{75+h*26.7:.1f},{y+125-v*.5:.1f}" for h,v in enumerate(r["profile"]))
        color = "#176b87" if i == 0 else "#b45309"
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{points}"/>')
        for h in (0,6,12,18,23):
            parts.append(f'<text x="{75+h*26.7:.1f}" y="{y+145}" text-anchor="middle" font-size="12">{h:02d}:00</text>')
        parts.append(f'<rect x="720" y="{y+8}" width="190" height="128" rx="8" fill="#f1f5f9"/>')
        labels = (f'IS: {s["interdaily_stability"]:.3f}', f'IV: {s["intradaily_variability"]:.3f}',
                  f'RA: {a["relative_amplitude"]:.3f}', f'M10 / L5: {a["m10"]:g} / {a["l5"]:g}')
        for j, label in enumerate(labels):
            parts.append(f'<text x="738" y="{y+35+24*j}" font-size="15">{label}</text>')
    parts.extend(['<text x="48" y="551" font-size="13">Clock-hour means; IS and IV use contiguous hourly values. No human data.</text>', '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-activity-profiles.svg"
    expected = render()
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Synthetic chart is stale.\n")
        print("Synthetic chart matches generated output.")
    else:
        path.write_text(expected, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
