"""Render a GTA VI-style photo HUD from a scene plan."""

import argparse
import json
from pathlib import Path

from PIL import Image

from render_hud import render
from scene_rules import resolve_plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path, help="source photo")
    parser.add_argument("plan", type=Path, help="path to the UTF-8 JSON scene plan")
    parser.add_argument("output", type=Path, help="destination PNG, JPEG, or WebP")
    parser.add_argument("--font", type=Path, help="optional path to a bold font file")
    args = parser.parse_args(argv)

    try:
        with args.plan.open(encoding="utf-8-sig") as handle:
            plan = resolve_plan(json.load(handle))
        render(args.photo, args.output, plan, font_path=args.font)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")

    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
