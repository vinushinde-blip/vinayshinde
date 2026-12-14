#!/usr/bin/env python3
"""Crop or fit an image to social media sizes.

Usage:
  social_resize.py --list
  social_resize.py IMAGE --preset instagram-portrait linkedin-post [--out DIR]
  social_resize.py IMAGE --preset all
  social_resize.py IMAGE --size 1200x800
  social_resize.py IMAGE --preset youtube-thumbnail --focus 0.3,0.4
  social_resize.py IMAGE --preset story --mode fit --pad "#111111"

Modes:
  cover (default)  fill the frame and crop the overflow, keeping --focus in view
  fit              show the whole image and pad the rest with --pad (or blur)

Needs Pillow (pip install Pillow). Sizes match references/social-media-specs.md;
platforms change their specs, so check them there before important work.
"""
import argparse
import os
import sys

try:
    from PIL import Image, ImageFilter, ImageOps
except ImportError:
    sys.exit("Pillow is required: pip install Pillow")

PRESETS = {
    # name: (width, height, note)
    "instagram-square": (1080, 1080, "Instagram feed 1:1"),
    "instagram-portrait": (1080, 1350, "Instagram feed 4:5, most screen space"),
    "instagram-grid": (1080, 1440, "Instagram feed 3:4, matches the profile grid"),
    "instagram-landscape": (1080, 566, "Instagram feed 1.91:1"),
    "story": (1080, 1920, "Instagram/Facebook Stories, Reels, TikTok, Shorts 9:16"),
    "facebook-post": (1080, 1350, "Facebook feed 4:5"),
    "facebook-link": (1200, 630, "Facebook link preview / Open Graph 1.91:1"),
    "facebook-cover": (1640, 624, "Facebook page cover (2x of 820x312)"),
    "linkedin-post": (1200, 627, "LinkedIn landscape image / link post"),
    "linkedin-square": (1080, 1080, "LinkedIn square post"),
    "linkedin-portrait": (1080, 1350, "LinkedIn portrait post 4:5"),
    "linkedin-banner": (1584, 396, "LinkedIn personal profile banner 4:1"),
    "x-post": (1600, 900, "X (Twitter) single image 16:9"),
    "x-header": (1500, 500, "X (Twitter) header 3:1"),
    "youtube-thumbnail": (1280, 720, "YouTube thumbnail 16:9"),
    "youtube-banner": (2560, 1440, "YouTube channel art; keep content in centre 1546x423"),
    "pinterest-pin": (1000, 1500, "Pinterest standard pin 2:3"),
    "og-image": (1200, 630, "Website share image (Open Graph / Twitter card)"),
}


def parse_size(s):
    try:
        w, h = (int(x) for x in s.lower().split("x"))
        if w <= 0 or h <= 0:
            raise ValueError
        return w, h
    except ValueError:
        raise argparse.ArgumentTypeError(f"size must look like 1200x630, got {s!r}")


def parse_focus(s):
    try:
        x, y = (float(v) for v in s.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("focus must look like 0.5,0.5")
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise argparse.ArgumentTypeError("focus values must be between 0 and 1")
    return x, y


def cover(img, w, h, focus):
    scale = max(w / img.width, h / img.height)
    rw, rh = max(w, round(img.width * scale)), max(h, round(img.height * scale))
    resized = img.resize((rw, rh), Image.LANCZOS)
    fx, fy = focus
    left = min(max(round(fx * rw - w / 2), 0), rw - w)
    top = min(max(round(fy * rh - h / 2), 0), rh - h)
    return resized.crop((left, top, left + w, top + h))


def fit(img, w, h, pad):
    scale = min(w / img.width, h / img.height)
    rw, rh = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    fg = img.resize((rw, rh), Image.LANCZOS)
    if pad == "blur":
        bg = cover(img, w, h, (0.5, 0.5)).filter(ImageFilter.GaussianBlur(radius=max(w, h) // 40))
    else:
        mode = "RGBA" if img.mode == "RGBA" else "RGB"
        bg = Image.new(mode, (w, h), pad)
    bg = bg.convert(img.mode)
    bg.paste(fg, ((w - rw) // 2, (h - rh) // 2), fg if img.mode == "RGBA" else None)
    return bg


def save(img, path, quality):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        if img.mode in ("RGBA", "LA", "P"):
            flat = Image.new("RGB", img.size, "white")
            rgba = img.convert("RGBA")
            flat.paste(rgba, mask=rgba.split()[-1])
            img = flat
        img.convert("RGB").save(path, quality=quality, optimize=True, progressive=True)
    elif ext == ".webp":
        img.save(path, quality=quality)
    else:
        img.save(path, optimize=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image", nargs="?")
    p.add_argument("--list", action="store_true", help="list presets and exit")
    p.add_argument("--preset", nargs="+", default=[], help="preset names, or 'all'")
    p.add_argument("--size", nargs="+", type=parse_size, default=[], help="custom WxH sizes")
    p.add_argument("--mode", choices=["cover", "fit"], default="cover")
    p.add_argument("--focus", type=parse_focus, default=(0.5, 0.5),
                   help="point to keep in frame when cropping, as x,y fractions (0,0 = top left)")
    p.add_argument("--pad", default="#ffffff", help="fit mode: padding colour, or 'blur'")
    p.add_argument("--out", default=None, help="output folder (default: next to the image)")
    p.add_argument("--format", choices=["jpg", "png", "webp"], default=None,
                   help="output format (default: png if the image has transparency, else jpg)")
    p.add_argument("--quality", type=int, default=90)
    args = p.parse_args(argv)

    if args.list:
        width = max(len(k) for k in PRESETS)
        for name, (w, h, note) in PRESETS.items():
            print(f"{name:<{width}}  {w:>4}x{h:<4}  {note}")
        return 0
    if not args.image:
        p.error("give an image, or --list")

    names = list(PRESETS) if args.preset == ["all"] else args.preset
    unknown = [n for n in names if n not in PRESETS]
    if unknown:
        p.error(f"unknown preset(s): {', '.join(unknown)}. See --list")
    targets = [(n, PRESETS[n][0], PRESETS[n][1]) for n in names]
    targets += [(f"{w}x{h}", w, h) for w, h in args.size]
    if not targets:
        p.error("give at least one --preset or --size")

    img = ImageOps.exif_transpose(Image.open(args.image))
    has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
    img = img.convert("RGBA" if has_alpha else "RGB")
    fmt = args.format or ("png" if has_alpha else "jpg")

    out_dir = args.out or os.path.dirname(os.path.abspath(args.image))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.image))[0]

    for name, w, h in targets:
        result = cover(img, w, h, args.focus) if args.mode == "cover" else fit(img, w, h, args.pad)
        suffix = "_fit" if args.mode == "fit" else ""
        path = os.path.join(out_dir, f"{stem}_{name}{suffix}.{fmt}")
        save(result, path, args.quality)
        upscaled = w > img.width or h > img.height
        warn = "  (warning: upscaled, source is smaller than target)" if upscaled else ""
        print(f"{path}  {w}x{h}{warn}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
