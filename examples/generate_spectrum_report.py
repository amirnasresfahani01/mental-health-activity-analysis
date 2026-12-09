"""Produce a deterministic synthetic FFT feature comparison."""
import io
import math
from datetime import datetime, timedelta
from pathlib import Path
from src.activity_spectrum import extract_spectrum


def demo():
    fixtures = {
        "Daily sinusoid": lambda h: round(1000 + 500 * math.cos(2 * math.pi * h / 24)),
        "Alternating hours": lambda h: 1000 + 100 * (-1)**h,
        "Mixed signal": lambda h: round(1000 + 400 * math.cos(2 * math.pi * h / 24)) + 100 * (-1)**h,
    }
    result = {}
    for name, profile in fixtures.items():
        stream = io.StringIO("timestamp,date,activity\n")
        stream.seek(0, 2)
        start = datetime(2024, 1, 1)
        for i in range(4320):
            stamp = start + timedelta(minutes=i)
            stream.write(f"{stamp:%Y-%m-%d %H:%M:%S},{stamp:%Y-%m-%d},{profile(stamp.hour)}\n")
        stream.seek(0)
        result[name] = extract_spectrum(stream)
    return result


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="390" viewBox="0 0 960 390" role="img">',
             '<title>Synthetic FFT feature comparison</title>',
             '<rect width="960" height="390" fill="#ffffff"/>',
             '<g font-family="sans-serif" fill="#142b42">',
             '<text x="40" y="40" font-size="26" font-weight="bold">Frequency-domain features | synthetic verification</text>',
             '<text x="40" y="68" font-size="14">Three invented complete days per fixture; no human data</text>',
             '<text x="260" y="100" font-size="14">Daily-bin power fraction (%)</text>',
             '<text x="750" y="100" font-size="14">Dominant period</text>']
    for i, (name, value) in enumerate(demo().items()):
        y = 128 + i * 70
        pct = value.daily_bin_power_fraction * 100
        width = round(pct * 4)
        parts.append(f'<text x="40" y="{y+20}" font-size="17">{name}</text>')
        parts.append(f'<rect x="260" y="{y}" width="400" height="28" rx="4" fill="#e2e8f0"/>')
        if width:
            parts.append(f'<rect x="260" y="{y}" width="{width}" height="28" rx="4" fill="#176b87"/>')
        parts.append(f'<text x="680" y="{y+20}" font-size="15">{pct:.1f}%</text>')
        parts.append(f'<text x="750" y="{y+20}" font-size="17">{value.dominant_period_hours:g} hours</text>')
    parts.extend(['<text x="40" y="364" font-size="13">Power at exactly 1/24 cycles/hour; excludes DC and corrects Nyquist weighting.</text>', '</g>', '</svg>'])
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "docs/assets/synthetic-spectrum.svg"
    expected = render()
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            parser.exit(1, "Synthetic spectrum figure is stale.\n")
        print("Synthetic spectrum figure matches generated output.")
    else:
        path.write_text(expected, encoding="utf-8", newline="\n")
