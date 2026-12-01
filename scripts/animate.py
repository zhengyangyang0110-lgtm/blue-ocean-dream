import argparse
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def main():
    parser = argparse.ArgumentParser(description="Animate light on a still illustration.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--focus", nargs=2, type=float, required=True, metavar=("X", "Y"))
    args = parser.parse_args()
    if any(not 0 <= coordinate <= 1 for coordinate in args.focus):
        parser.error("--focus coordinates must be between 0 and 1")
    if args.output.suffix.lower() != ".gif":
        parser.error("output must have a .gif extension")
    if args.output.exists():
        parser.error("output already exists")

    with Image.open(args.source) as source:
        base = source.convert("RGB")
    base.thumbnail((768, 768), Image.Resampling.LANCZOS)
    width, height = base.size
    x, y = (width * args.focus[0], height * args.focus[1])
    radius = max(2, min(width, height) * 0.05)
    gold = Image.new("RGB", base.size, (255, 204, 137))
    blue = Image.new("RGB", base.size, (172, 220, 246))
    frames = []
    for index in range(36):
        phase = 2 * pi * index / 36
        light = Image.new("L", base.size)
        draw = ImageDraw.Draw(light)
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=round(26+18*cos(phase)))
        light = light.filter(ImageFilter.GaussianBlur(radius * 0.62))
        sparkles = ImageDraw.Draw(light)
        for point in range(7):
            angle = phase + point * 2.4
            sx = x + radius * (0.5 + point * 0.11) * cos(angle)
            sy = y + radius * 0.52 * sin(angle)
            sparkles.point((round(sx), round(sy)), fill=round(76+53*sin(angle)))
        frame = Image.composite(gold, base, light)
        shimmer = Image.new("L", base.size)
        draw = ImageDraw.Draw(shimmer)
        for line in range(4):
            left = width * (0.12 + line * 0.13 + 0.025 * sin(phase + line))
            top = height * (0.023 + line * 0.017)
            draw.arc((left, top, left + width * 0.22, top + height * 0.025),
                     10, 160, fill=round(11 + 8 * sin(phase + line)), width=3)
        frames.append(Image.composite(blue, frame, shimmer.filter(ImageFilter.GaussianBlur(3))))

    # Build a shared palette from representative frames to reduce color flicker.
    samples = Image.new("RGB", (width * 3, height))
    for column, index in enumerate((0, 12, 24)):
        samples.paste(frames[index], (column * width, 0))
    palette = samples.quantize(colors=256)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(args.output, save_all=True, append_images=indexed[1:], duration=90, loop=0)


if __name__ == "__main__":
    main()
