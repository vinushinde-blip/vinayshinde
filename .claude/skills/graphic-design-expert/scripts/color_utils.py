#!/usr/bin/env python3
"""Colour contrast utilities based on WCAG 2.x.

Usage:
  color_utils.py contrast FG BG              Contrast ratio and WCAG pass/fail
  color_utils.py fix FG BG [--target 4.5]    Nearest FG shade that meets the target on BG
  color_utils.py palette C1 C2 [C3 ...]      Contrast of every pair in a palette
  color_utils.py shades COLOR [--steps 9]    Tints and shades of a colour, with contrast on white/black

Colours: #rgb, #rrggbb, rrggbb, rgb(r, g, b), or a basic name (white, black, ...).
"""
import argparse
import colorsys
import itertools
import re
import sys

# WCAG 2.x thresholds
LEVELS = [
    ("AA normal text", 4.5),
    ("AA large text / UI", 3.0),
    ("AAA normal text", 7.0),
    ("AAA large text", 4.5),
]


NAMED = {
    "white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0),
    "green": (0, 128, 0), "blue": (0, 0, 255), "gray": (128, 128, 128),
    "grey": (128, 128, 128), "yellow": (255, 255, 0), "orange": (255, 165, 0),
}


def parse_color(value):
    s = value.strip().lower()
    if s in NAMED:
        return NAMED[s]
    m = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", s)
    if m:
        rgb = tuple(int(g) for g in m.groups())
        if any(c > 255 for c in rgb):
            raise ValueError(f"RGB values must be 0-255: {value}")
        return rgb
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if not re.fullmatch(r"[0-9a-f]{6}", s):
        raise ValueError(f"Not a colour: {value}")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(c))) for c in rgb))


def luminance(rgb):
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def report(fg, bg):
    ratio = contrast(fg, bg)
    lines = [f"{to_hex(fg)} on {to_hex(bg)}: {ratio:.2f}:1"]
    for name, need in LEVELS:
        lines.append(f"  {'PASS' if ratio >= need else 'FAIL'}  {name} (needs {need}:1)")
    return ratio, "\n".join(lines)


def with_lightness(rgb, lightness):
    h, _, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    # Round to whole 0-255 values so every ratio checked is the one the hex code will give.
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, lightness, s))


def fix(fg, bg, target):
    """Return the FG variant (same hue/saturation) closest in lightness that meets target."""
    if contrast(fg, bg) >= target:
        return fg
    _, l0, _ = colorsys.rgb_to_hls(*(c / 255 for c in fg))
    best = None
    for direction in (-1, 1):  # darker, then lighter
        lo, hi = (0.0, l0) if direction < 0 else (l0, 1.0)
        end = lo if direction < 0 else hi
        if contrast(with_lightness(fg, end), bg) < target:
            continue  # this direction can never reach the target
        # binary search for the smallest change that still passes
        near, far = l0, end
        for _ in range(40):
            mid = (near + far) / 2
            if contrast(with_lightness(fg, mid), bg) >= target:
                far = mid
            else:
                near = mid
        cand = with_lightness(fg, far)
        delta = abs(far - l0)
        if best is None or delta < best[0]:
            best = (delta, cand)
    return best[1] if best else None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("contrast", help="contrast ratio of FG on BG")
    c.add_argument("fg")
    c.add_argument("bg")

    f = sub.add_parser("fix", help="adjust FG lightness until it meets the target on BG")
    f.add_argument("fg")
    f.add_argument("bg")
    f.add_argument("--target", type=float, default=4.5, help="ratio to reach (default 4.5 = AA text)")

    pl = sub.add_parser("palette", help="contrast matrix for a palette")
    pl.add_argument("colors", nargs="+")
    pl.add_argument("--min", type=float, default=4.5, help="ratio to flag pairs against (default 4.5)")

    sh = sub.add_parser("shades", help="tint/shade scale for a colour")
    sh.add_argument("color")
    sh.add_argument("--steps", type=int, default=9)

    args = p.parse_args(argv)
    try:
        if args.cmd == "contrast":
            _, text = report(parse_color(args.fg), parse_color(args.bg))
            print(text)
        elif args.cmd == "fix":
            fg, bg = parse_color(args.fg), parse_color(args.bg)
            res = fix(fg, bg, args.target)
            if res is None:
                print(f"No shade of {to_hex(fg)} reaches {args.target}:1 on {to_hex(bg)}. Change the background.")
                return 1
            if res == fg:
                print(f"{to_hex(fg)} already meets {args.target}:1 on {to_hex(bg)} ({contrast(fg, bg):.2f}:1).")
            else:
                print(f"Use {to_hex(res)} instead of {to_hex(fg)}: {contrast(res, bg):.2f}:1 on {to_hex(bg)}")
        elif args.cmd == "palette":
            cols = [parse_color(x) for x in args.colors]
            print(f"Pairs (flagged below {args.min}:1):")
            for a, b in itertools.combinations(cols, 2):
                r = contrast(a, b)
                flag = "ok " if r >= args.min else "LOW"
                print(f"  {flag} {to_hex(a)} / {to_hex(b)}: {r:.2f}:1")
        elif args.cmd == "shades":
            base = parse_color(args.color)
            white, black = (255, 255, 255), (0, 0, 0)
            n = max(2, args.steps)
            print(f"{'shade':<9} {'on white':>9} {'on black':>9}")
            for i in range(n):
                l = 0.95 - i * (0.85 / (n - 1))  # 95% -> 10% lightness
                s = with_lightness(base, l)
                print(f"{to_hex(s):<9} {contrast(s, white):>8.2f} {contrast(s, black):>8.2f}")
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
