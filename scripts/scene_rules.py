"""Resolve photo context into PS5 HUD rows."""

import random


class PlanError(ValueError):
    """A scene plan contains an invalid value."""


_FOOD_SCENES = ("food_ground", "food_held")
_VEHICLE_VARIANTS = ("auto", "slim_jim", "clone_key", "smash_only")
_VEHICLE_TYPES = ("older", "keyless", "unknown")
_VEHICLE_VARIANT_BY_TYPE = {"older": "slim_jim", "keyless": "clone_key"}
_TARGET_KEYS = {"scene", "x", "y", "align", "scale", "label", "fictional_brand"}
_LOCKED_CAR_KEYS = {"variant", "vehicle_type", "alarm", "tool_available"}

_SINGLE_ROWS = {
    "pickup": ("triangle", "PICK UP", "拾取", ()),
    "food_ground": ("triangle", "FOOD", "食物", ("health",)),
    "food_held": ("r1", "EAT", "食用", ("health",)),
    "coffee_machine": ("triangle", "POUR COFFEE", "倒咖啡", ("stamina", "focus")),
    "coffee_held": ("r1", "DRINK", "饮用", ("stamina", "focus")),
    "energy_drink_held": ("r1", "DRINK", "饮用", ("stamina", "focus")),
    "water_held": ("r1", "DRINK", "饮用", ("stamina", "focus")),
    "pet": ("triangle", "", "", ("focus",)),
    "vehicle_unlocked": ("triangle", "ENTER VEHICLE", "上车", ()),
}
_SCENES = (*_SINGLE_ROWS, "vehicle_locked", "waink_scan", "waink_reticle")


def _object(value, path, keys=None):
    if not isinstance(value, dict):
        raise PlanError(f"{path} must be an object")
    if keys is not None:
        for key in value:
            if key not in keys:
                raise PlanError(f"{path} has an unknown field: {key!r}")
    return value


def _choice(value, path, choices):
    if value not in choices:
        raise PlanError(f"{path} must be one of {', '.join(choices)}")
    return value


def _number(value, path, minimum, maximum):
    if type(value) not in (int, float) or not minimum <= value <= maximum:
        raise PlanError(f"{path} must be a number from {minimum} to {maximum}")
    return float(value)


def _boolean(value, path):
    if not isinstance(value, bool):
        raise PlanError(f"{path} must be true or false")
    return value


def _text(value, path, allow_empty):
    if not isinstance(value, str) or any(not char.isprintable() for char in value):
        raise PlanError(f"{path} must be one line of printable text")
    value = value.strip()
    if not value and not allow_empty:
        raise PlanError(f"{path} must contain text")
    return value


def _row(button, label, icons=(), trailing_icons=(), disabled=False):
    return {
        "button": button,
        "icons": list(icons),
        "text": label,
        "trailing_icons": list(trailing_icons),
        "disabled": disabled,
    }


def _vehicle_rows(target, path, language, rng):
    variant = _choice(target.get("variant", "auto"), f"{path}.variant", _VEHICLE_VARIANTS)
    vehicle_type = _choice(
        target.get("vehicle_type", "unknown"), f"{path}.vehicle_type", _VEHICLE_TYPES
    )
    alarm = _boolean(target.get("alarm", False), f"{path}.alarm")
    tool_available = _boolean(target.get("tool_available", True), f"{path}.tool_available")

    if variant == "auto":
        variant = _VEHICLE_VARIANT_BY_TYPE.get(vehicle_type)
        if variant is None:
            variant = rng.choice(("slim_jim", "clone_key"))

    rows = []
    if variant == "slim_jim" and tool_available:
        rows.append(_row("triangle", "撬锁" if language == "zh" else "SLIM JIM"))
    if variant == "clone_key":
        rows.append(
            _row(
                "triangle",
                "克隆钥匙" if language == "zh" else "CLONE KEY",
                disabled=not tool_available,
            )
        )
    rows.append(
        _row(
            "square",
            "砸窗" if language == "zh" else "SMASH WINDOW",
            trailing_icons=("alarm",) if alarm else (),
        )
    )
    return rows


def _single_rows(scene, target, path, language):
    button, english, chinese, icons = _SINGLE_ROWS[scene]
    if scene in _FOOD_SCENES:
        food_variant = _choice(
            target.get("food_variant", "regular"), f"{path}.food_variant", ("regular", "protein_bar")
        )
        if food_variant == "protein_bar":
            icons = ("health", "stamina")
            if scene == "food_ground":
                english, chinese = "PROTEIN BAR", "蛋白棒"
    return [_row(button, chinese if language == "zh" else english, icons)]


def _resolve_target(target, path, language, rng):
    target = _object(target, path)
    scene = _choice(target.get("scene"), f"{path}.scene", _SCENES)
    if scene == "waink_reticle":
        _object(target, path, {"scene", "x", "y", "scale"})
        return {
            "reticle": True,
            "x": _number(target.get("x", .5), f"{path}.x", 0, 1),
            "y": _number(target.get("y", .5), f"{path}.y", 0, 1),
            "scale": _number(target.get("scale", 1), f"{path}.scale", .25, 3),
        }
    keys = _TARGET_KEYS
    if scene in _FOOD_SCENES:
        keys = keys | {"food_variant"}
    if scene == "vehicle_locked":
        keys = keys | _LOCKED_CAR_KEYS
    if scene == "waink_scan":
        keys = keys | {"show_prompt"}
    _object(target, path, keys)

    x = _number(target.get("x"), f"{path}.x", 0, 1)
    y = _number(target.get("y"), f"{path}.y", 0, 1)
    align = _choice(target.get("align", "center"), f"{path}.align", ("left", "center", "right"))
    scale = _number(target.get("scale", 1), f"{path}.scale", 0.25, 3)

    if scene == "vehicle_locked":
        rows = _vehicle_rows(target, path, language, rng)
    elif scene == "waink_scan":
        show_prompt = _boolean(target.get("show_prompt", False), f"{path}.show_prompt")
        label = "AI爽窥" if language == "zh" else "WAINK IT"
        rows = [_row("r1", label, ("waink",)) if show_prompt else _row(None, "", ("waink",))]
    else:
        rows = _single_rows(scene, target, path, language)

    alternate = None
    if "fictional_brand" in target:
        alternate = _text(target["fictional_brand"], f"{path}.fictional_brand", allow_empty=False)
    if "label" in target:
        alternate = _text(target["label"], f"{path}.label", allow_empty=True)
    if alternate is not None:
        rows[0]["text"] = alternate.upper() if language == "en" else alternate
    return {"x": x, "y": y, "align": align, "scale": scale, "rows": rows}


def resolve_plan(plan: dict) -> dict:
    """Validate a scene plan and return the renderer's layout and rows."""
    plan = _object(plan, "plan", {"language", "seed", "targets"})
    language = _choice(plan.get("language", "en"), "language", ("en", "zh"))
    seed = plan.get("seed")
    if "seed" in plan and type(seed) is not int:
        raise PlanError("seed must be an integer")
    rng = random.Random(seed)
    targets = plan.get("targets")
    if not isinstance(targets, list) or not targets:
        raise PlanError("targets must be a non-empty list")
    return {
        "targets": [
            _resolve_target(target, f"targets[{index}]", language, rng)
            for index, target in enumerate(targets)
        ],
    }
