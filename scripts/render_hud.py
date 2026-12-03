"""Draw the interaction rows of a resolved life HUD plan onto a photo."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
import math
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps


class RenderError(ValueError):
    """The photo, render plan, or output cannot be rendered as requested."""


SUPERSAMPLE = 3
DARK = "#141219"
WHITE = "#fffdf8"
ICON_FILL = "#27242e"
STAT_COLORS = {
    "health": "#ff9bbc",
    "stamina": "#79e7d3",
    "focus": "#b88cf7",
    "alarm": "#fb7d88",
}
FACE_BUTTONS = {"triangle", "square", "cross", "circle"}
SHOULDER_BUTTONS = {"l1", "l2", "r1", "r2"}
OUTPUT_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
CJK = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\uff00-\uffef\U00020000-\U000323af]")
ASSETS = Path(__file__).resolve().parent.parent / "assets"
IMAGE_ICONS = {"waink": ASSETS / "waink.png"}
WAINK_RETICLE = ASSETS / "waink-reticle.png"


def _font_candidates(chinese: bool):
    if sys.platform == "win32":
        fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        names = ("msyhbd.ttc", "Dengb.ttf", "simhei.ttf") if chinese else ("ARIALNB.TTF", "arialbd.ttf")
        return [(fonts / name, 0) for name in names]
    if sys.platform == "darwin":
        return (
            [(Path("/System/Library/Fonts/PingFang.ttc"), 0),
             (Path("/System/Library/Fonts/LanguageSupport/PingFang.ttc"), 0),
             (Path("/System/Library/Fonts/Hiragino Sans GB.ttc"), 1)]
            if chinese else [(Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"), 0)]
        )
    if chinese:
        return [
            (Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 2),
            (Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"), 2),
            (Path("/usr/share/fonts/noto-cjk/NotoSansCJKsc-Bold.otf"), 0),
        ]
    return [(Path("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"), 0)]


@lru_cache(maxsize=64)
def _load_font(size: int, chinese: bool, font_path: str | None):
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except OSError as error:
            raise RenderError(f"Cannot load font {font_path!r}. Supply a readable TTF, TTC, or OTF file.") from error

    candidates = _font_candidates(chinese)
    if not chinese:
        candidates.insert(0, (ASSETS / "BarlowCondensed-ExtraBold.ttf", 0))
    for path, index in candidates:
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size, index=index)
            except OSError:
                continue
    if chinese:
        raise RenderError("Chinese text needs a CJK font. Install Noto Sans CJK or pass --font FILE.")
    return ImageFont.load_default(size=size)


def _check_chinese_glyphs(font, text: str):
    missing = font.getmask("\U0010ffff")
    reference = missing.size, bytes(missing)
    for character in set(CJK.findall(text)):
        glyph = font.getmask(character)
        if (glyph.size, bytes(glyph)) == reference:
            raise RenderError(f"The selected font lacks {character!r}. Pass a suitable CJK font with --font.")


@lru_cache(maxsize=len(IMAGE_ICONS) + 1)
def _load_overlay(path):
    with Image.open(path) as source:
        return source.convert("RGBA")


def _circle(draw, x, y, diameter, fill, outline=None, width=1):
    radius = diameter / 2
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill, outline, width)


def _points(x, y, diameter, path):
    return [(x + px * diameter, y + py * diameter) for px, py in path]


def _draw_button(draw, name, x, y, diameter, width):
    edge = max(1, round(diameter * .035))
    if name in SHOULDER_BUTTONS:
        radius = diameter * .35
        draw.rounded_rectangle((x - width / 2, y - radius, x + width / 2, y + radius),
                               radius=radius * .35, fill=WHITE, outline=DARK, width=edge)
        font = _load_font(round(diameter * .56), False, None)
        label = name.upper()
        left, top, right, bottom = font.getbbox(label)
        draw.text((x - (left + right) / 2, y - (top + bottom) / 2), label, fill=DARK, font=font)
        return

    _circle(draw, x, y, diameter, WHITE, DARK, edge)
    stroke = max(2, round(diameter * .072))
    if name == "circle":
        _circle(draw, x, y, diameter * .52, None, DARK, stroke)
    elif name == "triangle":
        triangle = [(0, -.27), (.27, .20), (-.27, .20), (0, -.27)]
        draw.line(_points(x, y, diameter, triangle), DARK, stroke, joint="curve")
    elif name == "square":
        offset = diameter * .225
        draw.rectangle((x - offset, y - offset, x + offset, y + offset), outline=DARK, width=stroke)
    else:
        for slope in (-1, 1):
            line = [(-.18, -.18 * slope), (.18, .18 * slope)]
            draw.line(_points(x, y, diameter, line), DARK, stroke)


def _draw_stat(draw, name, x, y, diameter):
    color = STAT_COLORS[name]
    _circle(draw, x, y, diameter, DARK)
    _circle(draw, x, y, diameter * .91, ICON_FILL, color, max(1, round(diameter * .052)))

    if name == "health":
        heart = []
        for step in range(80):
            angle = math.tau * step / 80
            x_pos = 16 * math.sin(angle) ** 3
            y_pos = (13 * math.cos(angle) - 5 * math.cos(2 * angle)
                     - 2 * math.cos(3 * angle) - math.cos(4 * angle))
            heart.append((x_pos * .018, -y_pos * .018 - .045))
        draw.polygon(_points(x, y, diameter, heart), color)
    elif name == "stamina":
        bolt = [(0.09, -.32), (-.26, .045), (-.01, .045), (-.085, .32),
                (.26, -.045), (.015, -.045)]
        draw.polygon(_points(x, y, diameter, bolt), color)
    elif name == "focus":
        top = [(-.32 + .64 * step / 20, -.19 * math.sin(math.pi * step / 20)) for step in range(21)]
        eye = top + [(px, -py) for px, py in reversed(top[1:-1])]
        draw.polygon(_points(x, y, diameter, eye), color)
        _circle(draw, x, y, diameter * .16, ICON_FILL)
    else:
        shield = [(0, -.27), (.22, -.17), (.22, .07), (.15, .17), (0, .28),
                  (-.15, .17), (-.22, .07), (-.22, -.17), (0, -.27)]
        stroke = max(1, round(diameter * .047))
        draw.line(_points(x, y, diameter, shield), color, stroke, joint="curve")
        draw.line(_points(x, y, diameter, [(0, -.10), (0, .045)]), color, stroke)
        _circle(draw, x, y + diameter * .124, diameter * .055, color)


@dataclass
class Row:
    parts: list[tuple[str, str, int]]
    width: int
    height: int
    font: ImageFont.FreeTypeFont | None
    text_box: tuple[int, int, int, int]
    stroke: int
    disabled: bool


def _measure_row(row, diameter, gap, font_path):
    button = row["button"]
    parts = []
    if button is not None:
        if button not in FACE_BUTTONS | SHOULDER_BUTTONS:
            raise RenderError(f"Unknown PS5 button {button!r}.")
        width = round(diameter * 1.17) if button in SHOULDER_BUTTONS else diameter
        parts.append(("button", button, width))
    text = row.get("text", "")
    chinese = bool(CJK.search(text))
    stroke = max(1, round(diameter * .052))
    font = None
    text_box = (0, 0, 0, 0)
    parts.extend(("icon", icon, diameter) for icon in row.get("icons", []))
    if text:
        font = _load_font(max(1, round(diameter * (.77 if chinese else .97))), chinese, font_path)
        if chinese:
            _check_chinese_glyphs(font, text)
        text_box = font.getbbox(text, stroke_width=stroke)
        parts.append(("text", text, text_box[2] - text_box[0]))
    parts.extend(("icon", icon, diameter) for icon in row.get("trailing_icons", []))
    for kind, value, _ in parts:
        if kind == "icon" and value not in STAT_COLORS and value not in IMAGE_ICONS:
            raise RenderError(f"Unknown HUD icon {value!r}.")
    width = sum(part[2] for part in parts) + gap * (len(parts) - 1)
    height = max(diameter, text_box[3] - text_box[1])
    return Row(parts, width, height, font, text_box, stroke, row.get("disabled", False))


def _paint_row(layer, row, left, top, diameter, gap):
    draw = ImageDraw.Draw(layer)
    center_y = top + row.height / 2
    for kind, value, width in row.parts:
        center_x = left + width / 2
        if kind == "button":
            _draw_button(draw, value, center_x, center_y, diameter, width)
        elif kind == "icon":
            if value in IMAGE_ICONS:
                icon = _load_overlay(IMAGE_ICONS[value]).resize((diameter, diameter), Image.Resampling.LANCZOS)
                layer.alpha_composite(icon, (left, top + (row.height - diameter) // 2))
            else:
                _draw_stat(draw, value, center_x, center_y, diameter)
        else:
            box = row.text_box
            draw.text((left - box[0], center_y - (box[1] + box[3]) / 2), value, fill=WHITE,
                      font=row.font, stroke_width=row.stroke, stroke_fill=DARK)
        left += width + gap


def _draw_group(group, frame_size, font_path):
    short_side = min(frame_size)
    margin = max(1, round(short_side * .025))
    available_width = (frame_size[0] - margin * 2) * SUPERSAMPLE
    available_height = (frame_size[1] - margin * 2) * SUPERSAMPLE
    diameter = round(short_side * .056 * group.get("scale", 1) * SUPERSAMPLE)
    diameter = max(diameter, 3 * SUPERSAMPLE)
    padding = 2 * SUPERSAMPLE
    while diameter >= 3 * SUPERSAMPLE:
        gap = max(2, round(diameter * .16))
        line_gap = max(2, round(diameter * .20))
        rows = [_measure_row(row, diameter, gap, font_path) for row in group["rows"]]
        width = max(row.width for row in rows) + padding * 2
        height = sum(row.height for row in rows) + line_gap * (len(rows) - 1) + padding * 2
        if width <= available_width and height <= available_height:
            break
        ratio = min(available_width / width, available_height / height)
        diameter = min(diameter - 1, math.floor(diameter * ratio))
    else:
        raise RenderError("The HUD cannot fit this image. Try a larger image or shorter text.")

    patch = Image.new("RGBA", (width, height))
    row_top = padding
    for row in rows:
        if row.disabled:
            layer = Image.new("RGBA", (width, row.height + padding * 2))
            _paint_row(layer, row, padding, padding, diameter, gap)
            layer.putalpha(layer.getchannel("A").point(lambda alpha: round(alpha * .43)))
            patch.alpha_composite(layer, (0, row_top - padding))
        else:
            _paint_row(patch, row, padding, row_top, diameter, gap)
        row_top += row.height + line_gap
    patch = patch.resize((math.ceil(width / SUPERSAMPLE), math.ceil(height / SUPERSAMPLE)),
                         Image.Resampling.LANCZOS)
    return patch, margin


def _read_photo(path):
    try:
        with Image.open(path) as source:
            if getattr(source, "n_frames", 1) > 1:
                raise RenderError("Provide a single-frame photo.")
            source = ImageOps.exif_transpose(source)
            profile = source.info.get("icc_profile")
            alpha = "A" in source.getbands() or "transparency" in source.info
            if profile and source.mode not in {"RGB", "RGBA", "P"}:
                input_profile = ImageCms.getOpenProfile(BytesIO(profile))
                srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
                converted = ImageCms.profileToProfile(source, input_profile, srgb, outputMode="RGB")
                if alpha:
                    converted.putalpha(source.convert("RGBA").getchannel("A"))
                source = converted
                profile = srgb.tobytes()
            return source.convert("RGBA"), alpha, profile
    except (OSError, Image.DecompressionBombError, ImageCms.PyCMSError) as error:
        raise RenderError(f"Cannot read photo {path}: {error}") from error


def _save_photo(photo, path, output_format, alpha, profile):
    options = {"icc_profile": profile} if profile else {}
    if output_format == "JPEG":
        if alpha:
            background = Image.new("RGB", photo.size, WHITE)
            background.paste(photo, mask=photo.getchannel("A"))
            photo = background
        options.update(quality=95, subsampling=0)
    if output_format == "WEBP":
        options.update(lossless=True, exact=True)
    if not alpha or output_format == "JPEG":
        photo = photo.convert("RGB")

    temporary_path = None
    try:
        with NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as stream:
            temporary_path = Path(stream.name)
            photo.save(stream, format=output_format, **options)
        temporary_path.replace(path)
    except (OSError, ValueError) as error:
        raise RenderError(f"Cannot save photo {path}: {error}") from error
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def render(input_path, output_path, plan, font_path=None):
    """Composite resolved interaction rows and scan reticles onto a photo."""
    source = Path(input_path)
    output = Path(output_path)
    if source.resolve() == output.resolve():
        raise RenderError("Choose an output path separate from the original photo.")
    output_format = OUTPUT_FORMATS.get(output.suffix.lower())
    if output_format is None:
        raise RenderError("Use a .png, .jpg, .jpeg, or .webp output filename.")
    font_path = str(font_path) if font_path is not None else None
    photo, alpha, profile = _read_photo(source)

    for group in plan["targets"]:
        if group.get("reticle"):
            size = max(1, round(min(photo.size) * .067 * group["scale"]))
            patch = _load_overlay(WAINK_RETICLE).resize((size, size), Image.Resampling.LANCZOS)
            left = round(group["x"] * photo.width - size / 2)
            top = round(group["y"] * photo.height - size / 2)
            photo.alpha_composite(patch, (left, top))
            continue
        patch, margin = _draw_group(group, photo.size, font_path)
        alignment = {"left": 0, "center": .5, "right": 1}[group.get("align", "center")]
        left = round(group["x"] * photo.width - alignment * patch.width)
        top = round(group["y"] * photo.height)
        left = max(margin, min(left, photo.width - patch.width - margin))
        top = max(margin, min(top, photo.height - patch.height - margin))
        photo.alpha_composite(patch, (left, top))
    _save_photo(photo, output, output_format, alpha, profile)
    return output
