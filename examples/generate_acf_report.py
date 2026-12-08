"""Generate an hourly ACF figure using only invented activity profiles."""
import io
from datetime import datetime, timedelta
from pathlib import Path
from src.activity_autocorrelation import extract_autocorrelation


def demo():
    results = {}
    for name, profile in (
        ("Daily block", [200 if 8 <= h < 18 else 20 for h in range(24)]),
        ("Alternating hours", [200 if h % 2 else 20 for h in range(24)]),
    ):
        stream = io.StringIO("timestamp,date,activity\n")
        stream.seek(0, 2)
        start = datetime(2024, 1, 1)
        for i in range(4320):
            t = start + timedelta(minutes=i)
            stream.write(f"{t:%Y-%m-%d %H:%M:%S},{t:%Y-%m-%d},{profile[t.hour]}\n")
        stream.seek(0)
        results[name] = dict(extract_autocorrelation(stream, lags=tuple(range(1, 49))).correlations)
    return results


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="460" viewBox="0 0 960 460" role="img">',
             '<title>Synthetic hourly autocorrelation by lag</title>',
             '<rect width="960" height="460" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="48" y="40" font-size="25" font-weight="bold">Hourly autocorrelation | synthetic verification</text>',
             '<text x="48" y="66" font-size="15">Three invented complete days per fixture; no human data</text>']
    for value in (-1, -.5, 0, .5, 1):
        y = 235 - 125 * value
        parts.append(f'<path d="M75 {y:g} H910" stroke="#dbe4ed"/>')
        parts.append(f'<text x="64" y="{y+4:g}" text-anchor="end" font-size="12">{value:g}</text>')
    for lag in (1, 12, 24, 36, 48):
        x = 75 + (lag-1)*835/47
        parts.append(f'<path d="M{x:.2f} 110 V360" stroke="#e2e8f0" stroke-dasharray="3 4"/>')
        parts.append(f'<text x="{x:.2f}" y="380" text-anchor="middle" font-size="12">{lag}</text>')
    for i, (name, values) in enumerate(demo().items()):
        color = ("#176b87", "#b45309")[i]
        points = " ".join(f"{75+(lag-1)*835/47:.2f},{235-125*v:.2f}" for lag, v in values.items())
        parts.append(f'<polyline points="{points}" stroke="{color}" stroke-width="2.5" fill="none"/>')
        parts.append(f'<text x="{75+i*430}" y="410" font-size="14" fill="{color}">{name}: lag 24 = {values[24]:.3f}</text>')
    parts.extend(['<text x="910" y="399" text-anchor="end" font-size="12">Lag (hours)</text>',
                  '<text x="48" y="442" font-size="12">Global mean and full-series denominator; finite-record taper is expected.</text>',
                  '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-autocorrelation.svg"
    expected = render()
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Synthetic ACF chart is stale.\n")
        print("Synthetic ACF chart matches generated output.")
    else:
        path.write_text(expected, encoding="utf-8", newline="\n")
