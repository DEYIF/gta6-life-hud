<p align="center"><strong>简体中文</strong> · <a href="README.en.md">English</a></p>

<h1 align="center"><img src="assets/readme-cover.webp" alt="GTA 6 Life HUD" width="900"></h1>

<p align="center"><strong>给生活照加上 GTA VI 风格的 PS5 互动提示。</strong><br>让 Codex 配置场景，用 Python 本地合成，或在修图软件里手动贴图。</p>

<p align="center">
  <a href="#gallery">效果示例</a> ·
  <a href="#manual">手动素材</a> ·
  <a href="#codex">Codex Skill</a> ·
  <a href="#cli">命令行</a>
</p>

<a name="gallery"></a>

## 效果示例

<table>
  <tr>
    <td width="50%"><a href="examples/02-hot-pot-hud.png"><img src="examples/02-hot-pot-hud.png" alt="潮汕牛肉火锅旁的三角按键、粉色生命图标和物品名" width="100%"></a></td>
    <td width="50%"><a href="examples/03-water-and-model-car-hud.png"><img src="examples/03-water-and-model-car-hud.png" alt="矿泉水和模型车旁的 PS5 互动提示" width="100%"></a></td>
  </tr>
  <tr>
    <td align="center"><strong>潮汕牛肉火锅</strong></td>
    <td align="center"><strong>矿泉水与模型车</strong></td>
  </tr>
</table>

提示由按键、状态图标和可自定义的短标签组成。手持饮品可显示 `R1`、精力与专注，猫狗可以只显示 `△` 和专注，车辆支持双行提示和警报图标。标签支持简体中文和英文。 [场景规则](references/scenes.md) · [更多示例](examples)

<a name="manual"></a>

## 手动贴图

素材目录含 **57 张透明 PNG**，包括 PS5 按键、状态图标、无字组合、中英预设，以及 AI 爽窥徽标和取景器四角框。可在 GitHub 打开单张 PNG 下载，也可以用仓库首页的 **Code → Download ZIP** 下载全部文件。 [浏览素材](out/GTA6-Life-HUD-Assets) · [使用说明](out/GTA6-Life-HUD-Assets/README.txt) · [AI 爽窥徽标](assets/waink.png) · [四角扫描框](assets/waink-reticle.png)

选好 PNG 后，把它作为新图层拖进修图软件，等比缩放，再放到互动对象附近。自定义文字时，使用无字组合并添加文字图层。圆形按键的直径可以先调到照片短边的 4–6%。

<p align="center"><a href="out/GTA6-Life-HUD-Assets/Preview.png"><img src="out/GTA6-Life-HUD-Assets/Preview.png" alt="透明素材预览，包含按键、状态图标、无字组合和中英预设" width="740"></a></p>

<a name="codex"></a>

## 在 Codex 中使用

1. 把完整的 `gta6-life-hud` 文件夹放进项目的 `.agents/skills/`，或放进个人目录的 `~/.agents/skills/`。安装完成后可按需重启 Codex。 [Codex Skills 文档](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
2. 附上照片并调用 `$gta6-life-hud`。可以指定 HUD 的语言、互动对象和标签。 [Skill 工作流](SKILL.md)

> $gta6-life-hud 给手里的咖啡加英文饮用提示，HUD 上的品牌名用 BAD HABIT BREW。

> $gta6-life-hud 在地标上方加一个 AI 爽窥扫描标记。

> $gta6-life-hud 把带六瓣准星的 AI 爽窥扫描框对准车身中央。

虚构品牌可用在 HUD 标签上，合成器会保留照片中的包装和原有文字。

<a name="cli"></a>

## 在本地用 Python 合成

需要 **Python 3.10 或更新版本**。克隆仓库并安装依赖。

~~~sh
git clone https://github.com/DEYIF/gta6-life-hud.git
cd gta6-life-hud
python -m pip install -r requirements.txt
~~~

把照片保存为仓库根目录下的 `photo.jpg`，或在下面的命令中换成实际路径。

~~~sh
python scripts/life_hud.py photo.jpg examples/coffee.en.json coffee-gta6-hud.png
~~~

示例配置会生成一条英文饮用提示。将 `scene` 改为适合照片的场景，并调整 `x`、`y` 将提示组移到目标附近。另有一个带警报图标的中文车辆示例。 [英文咖啡配置](examples/coffee.en.json) · [中文车辆配置](examples/vehicle.zh.json) · [JSON 字段说明](references/scenes.md#json-plan)

输出格式由扩展名决定，支持 PNG、JPEG 和 WebP。英文默认使用随附的 Barlow Condensed ExtraBold，中文使用系统 CJK 字体。渲染中文时也可以通过 `--font <字体文件>` 指定字体。

## 参与贡献

欢迎提交场景示例、文档改进和修复。反馈渲染问题时，可以附上使用的 JSON、命令及输出截图。 [GitHub Issues](https://github.com/DEYIF/gta6-life-hud/issues)

## 许可

项目代码、文档及自行绘制的示意图采用 MIT 许可。随附的 Barlow 字体由 Barlow Project Authors 发布，采用 SIL Open Font License 1.1。 [MIT](LICENSE) · [字体许可](assets/Barlow-OFL.txt)
