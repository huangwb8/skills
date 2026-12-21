"""Two passing pulses, one string. An original short, not a project template."""

import argparse
import json
import math
import sys
import wave
from pathlib import Path

import PIL
from PIL import Image, ImageDraw, ImageFont
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render import render  # noqa: E402

W, H, F = 960, 540, 24
PAPER, INK, RED, BLUE = "#F5EFDE", "#1B2726", "#DE422C", "#157677"


def mix(path):
    # Absolute sample positions; the centre is quiet as the two pulses cancel.
    t = np.arange(48000 * 10) / 48000
    audio = np.zeros_like(t)
    for when, hz in [
        (0.3, 220),
        (1.2, 330),
        (3, 440),
        (6.9, 330),
        (7.8, 220),
        (8.7, 165),
    ]:
        x = np.maximum(t - when, 0)
        audio += (
            0.19 * np.sin(2 * np.pi * hz * x) * (1 - np.exp(-x * 70)) * np.exp(-2.7 * x)
        )
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
        out.writeframes((audio * 32767).astype("<i2").tobytes())


def paint(shot):
    # Supersample one drawing. A fixed camera lets cancellation be the cut.
    x = np.arange(112, 1809, 2)
    fonts = {s: ImageFont.load_default(size=2 * s) for s in (14, 18, 24, 50)}
    for n in range(shot["start"], shot["end"]):
        im = Image.new("RGB", (2 * W, 2 * H), PAPER)
        d = ImageDraw.Draw(im)

        def label(x, y, text, size=18, color=INK):
            d.text((x * 2, y * 2), text, color, font=fonts[size], anchor="lt")

        def curve(y, color, width):
            d.line(list(zip(x.tolist(), y.astype(int).tolist())), color, width, "curve")

        label(56, 40, "WAVE   /   01", 14)
        label(751, 40, "LINEAR MEDIUM", 14)
        d.line((112, 152, 1808, 152), INK, 3)
        label(54, 98, shot["line"], 50)
        label(752, 108, "A", 24, RED)
        label(785, 108, "+", 24)
        label(816, 108, "B", 24, BLUE)
        label(848, 108, "= y", 24)
        for i in range(112, 1810, 53):
            d.line((i, 550, i, 564), "#BFB8A6", 2)
        # Hold the simulation, not the soundtrack. The display reports model time.
        clock = 120 + math.copysign(max(0, abs(n - 120) - 8) * 120 / 112, n - 120)
        if clock == 120:
            label(660, 181, "HOLD   /   y = 0", 18)
        centre = 960 + (clock - 120) * 5.3
        a = -200 * np.exp(-(((x - centre) / 112) ** 2))
        b = 200 * np.exp(-(((x - (1920 - centre)) / 112) ** 2))
        curve(557 + a, RED, 6)
        curve(557 + b, BLUE, 6)
        curve(557 + a + b, INK, 11)
        for position, peak, c in [(centre, 357, RED), (1920 - centre, 757, BLUE)]:
            d.ellipse((position - 13, peak - 13, position + 13, peak + 13), fill=c)
        # Two miniature source traces stay visible even under the resultant.
        for start, trace, colour, name in [(112, a, RED, "A"), (1000, b, BLUE, "B")]:
            label(start // 2, 437, name, 18, colour)
            d.line(
                list(
                    zip(
                        (start + 75 + (x - 112) * 0.42).astype(int).tolist(),
                        (890 + trace * 0.29).astype(int).tolist(),
                    )
                ),
                colour,
                5,
            )
        d.line((112, 993, 1808, 993), "#C4BEAF", 3)
        d.line((112, 993, 112 + 1696 * n / 239, 993), INK, 5)
        label(56, 510, "POSITION   /   idealised displacement, not energy", 14)
        label(804, 510, f"{clock / F:04.1f}  SEC", 14)
        yield im.resize((W, H), Image.Resampling.LANCZOS).tobytes()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    args = p.parse_args()
    root = args.directory
    root.mkdir(parents=True, exist_ok=False)
    mix(root / "score.wav")
    shots = []
    for uid, start, end, title, purpose in [
        ("approach", 0, 84, "Two pulses approach.", "Identify opposite displacements"),
        (
            "cross",
            84,
            156,
            "At 5 s, they cancel.",
            "Show the sum is exactly zero only at overlap",
        ),
        (
            "leave",
            156,
            240,
            "Both travel on.",
            "Distinguish cancellation from destruction",
        ),
    ]:
        shots.append(
            dict(
                id=uid,
                start=start,
                end=end,
                engine="Pillow",
                purpose=purpose,
                line=title,
            )
        )
    spec = root / "project.json"
    spec.write_text(
        json.dumps(
            dict(
                width=W,
                height=H,
                fps=str(F),
                audio=True,
                shots=shots,
                assets={
                    "score": {
                        "source": "local synthesis",
                        "rights": "original",
                        "path": "score.wav",
                    }
                },
            ),
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            render(
                spec,
                "master.mp4",
                paint,
                sources=[__file__],
                versions=[PIL.__version__, np.__version__],
                audio="score",
            )
        )
    )


if __name__ == "__main__":
    main()
