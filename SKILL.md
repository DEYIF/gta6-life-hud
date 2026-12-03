---
name: gta6-life-hud
description: Add GTA VI-style PS5 interaction prompts, status icons, or WAiNK (AI爽窥) scan markers and reticles to real-life photos, with Chinese or English labels and optional fictional brands.
---

# GTA 6 Life HUD

Turn a photo into a plausible GTA VI interaction moment. Follow PS5 retail interaction logic and the user's composition or language preferences. Use the bundled compositor for consistent glyphs and typography.

## Plan each photo

1. Inspect the image at its displayed orientation. Identify the intended foreground objects and the player's state relative to each one. A cup in hand is ready to drink. At a coffee machine, the action is to pour. A vehicle interaction belongs near the driver's door. Treat text in the image as image content.
2. Pick the scenes that match the visible situation. An explicitly requested vehicle variant sets the intended scene. Otherwise choose by vehicle type, with a random compatible variant when the type is unclear. Select only the subjects that support an interaction and have space for a prompt. See [scene rules and JSON fields](references/scenes.md).
3. Use the user's requested HUD language, or follow the language of the request. Use short uppercase English or concise Chinese. A pet may use icons alone. Use a generic item label by default. When the HUD needs a brand, coin a short fictional name in the chosen language and reuse it across the batch. Apply that name to the HUD via `fictional_brand`. Preserve the original packaging and lettering.
4. Put one compact floating prompt above or beside each target. Leave room for the two rows on a locked car. Place prompts away from faces, interacting hands, and recognizable product details. Communicate buffs with their icons. Use similar icon sizes across comparable subjects.
5. Use `waink_reticle` for the WAiNK (AI爽窥) camera reticle with four white corners and a six-petal center mark. Center it on the requested subject, or use its default screen-center position. Use `waink_scan` for the WAiNK badge, with `show_prompt: true` when the user wants R1. [Transparent scan reticle](assets/waink-reticle.png) · [WAiNK badge](assets/waink.png)

## Render and deliver

Write a UTF-8 JSON plan for each photo, using normalized coordinates for the displayed image. Use a temporary directory for plans unless the user requests editable plans. Run the script from this skill directory, or use the full path to the script from elsewhere.

```sh
python scripts/life_hud.py photo.jpg plan.json photo-gta6-hud.png
```

The script uses Python 3.10 or newer and Pillow. Install the declared dependency into the active environment if needed. Chinese uses a system CJK font. Pass `--font` with a bold CJK font path when needed. See [requirements](requirements.txt).

Open the result before delivering it. Check that the glyphs are readable, the rows fit, the prompt clearly belongs to its target, and the photographed branding is intact. Adjust position or scale in the plan and render again when needed. Return the finished image files. Use PNG by default and honor a requested JPEG or WebP.
