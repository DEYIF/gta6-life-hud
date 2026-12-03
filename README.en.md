<p align="center"><a href="README.md">简体中文</a> · <strong>English</strong></p>

<h1 align="center"><img src="assets/readme-cover.webp" alt="GTA 6 Life HUD" width="900"></h1>

<p align="center"><strong>Add GTA VI-style PS5 interaction prompts to everyday photos.</strong><br>Set up a scene with Codex, render it locally with Python, or place the overlays by hand.</p>

<p align="center">
  <a href="#gallery">Gallery</a> ·
  <a href="#manual">Overlay assets</a> ·
  <a href="#codex">Codex Skill</a> ·
  <a href="#cli">Command line</a>
</p>

<a name="gallery"></a>

## Gallery

<table>
  <tr>
    <td width="50%"><a href="examples/02-hot-pot-hud.png"><img src="examples/02-hot-pot-hud.png" alt="Chaoshan beef hot pot with a triangle prompt, pink health icon, and item label" width="100%"></a></td>
    <td width="50%"><a href="examples/03-water-and-model-car-hud.png"><img src="examples/03-water-and-model-car-hud.png" alt="PS5 interaction prompts beside bottled water and a model car" width="100%"></a></td>
  </tr>
  <tr>
    <td align="center"><strong>Chaoshan beef hot pot</strong></td>
    <td align="center"><strong>Bottled water and model car</strong></td>
  </tr>
</table>

Each prompt combines a button, optional status icons, and a customizable label. A drink in hand can show `R1`, stamina, and focus. A pet can use `△` and focus alone. Vehicles support two-row prompts and an alarm icon. Labels can be in Simplified Chinese or English. [Scene rules](references/scenes.md) · [More examples](examples)

<a name="manual"></a>

## Edit by hand

The asset folder contains **57 transparent PNGs**, including PS5 buttons, status icons, icon strips, bilingual presets, the WAiNK badge, and its four-corner camera reticle. Open an individual PNG on GitHub to download it, or use **Code → Download ZIP** on the repository home page for all files. [Browse assets](out/GTA6-Life-HUD-Assets) · [Asset guide in Chinese](out/GTA6-Life-HUD-Assets/README.txt) · [WAiNK badge](assets/waink.png) · [Camera reticle](assets/waink-reticle.png)

Drag a PNG into your photo editor as a new layer, resize it proportionally, and place it near the subject. To write your own label, use an icon strip and add a text layer. A good starting diameter for the round buttons is 4–6% of the photo’s shorter edge.

<p align="center"><a href="out/GTA6-Life-HUD-Assets/Preview.png"><img src="out/GTA6-Life-HUD-Assets/Preview.png" alt="Preview of the transparent buttons, status icons, icon strips, and bilingual presets" width="740"></a></p>

<a name="codex"></a>

## Use the Codex Skill

1. Place the full `gta6-life-hud` folder in your project’s `.agents/skills/` or in `~/.agents/skills/` for personal use. Restart Codex if needed. [Codex Skills documentation](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
2. Attach your photo and invoke `$gta6-life-hud`. You can specify the HUD language, subjects, and labels. [Skill workflow](SKILL.md)

> $gta6-life-hud Add an English drink prompt to the coffee in my hand. Use BAD HABIT BREW as the HUD label.

> $gta6-life-hud Add a WAiNK scan marker above the landmark.

> $gta6-life-hud Aim the WAiNK reticle with its six-petal center mark at the car.

The HUD can display a fictional brand as its label. The compositor leaves the packaging and existing lettering in the photo intact.

<a name="cli"></a>

## Render locally with Python

You’ll need **Python 3.10 or later**. Clone the repository and install its dependencies.

~~~sh
git clone https://github.com/DEYIF/gta6-life-hud.git
cd gta6-life-hud
python -m pip install -r requirements.txt
~~~

Save your photo as `photo.jpg` in the repository root or substitute its path in the command.

~~~sh
python scripts/life_hud.py photo.jpg examples/coffee.en.json coffee-gta6-hud.png
~~~

This sample renders an English drink prompt. Change `scene` to match your photo and adjust `x` and `y` to move the prompt near its subject. The Chinese vehicle sample includes an alarm icon. [English coffee plan](examples/coffee.en.json) · [Chinese vehicle plan](examples/vehicle.zh.json) · [JSON field reference](references/scenes.md#json-plan)

The output extension selects PNG, JPEG, or WebP. English uses the bundled Barlow Condensed ExtraBold font by default. Chinese uses a system CJK font. Pass `--font <font-file>` to select a font.

## Contributing

Scene examples, documentation improvements, and fixes are welcome. When reporting a rendering issue, include your JSON plan, the command, and a screenshot of the result. [GitHub Issues](https://github.com/DEYIF/gta6-life-hud/issues)

## License

The project’s code, documentation, and original illustrations use the MIT License. The bundled Barlow font by the Barlow Project Authors uses the SIL Open Font License 1.1. [MIT](LICENSE) · [Font license](assets/Barlow-OFL.txt)
