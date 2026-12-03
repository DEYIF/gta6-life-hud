# GTA 6 Life HUD

把生活照做成 GTA VI 风格的互动截图。上传照片，指定中文或英文，Skill 会根据物品和互动状态放上 PS5 按键、属性图标和短标签。

![提示示例，手持咖啡、锁着的车辆和可抚摸的宠物](examples/preview.png)

- 手里拿着咖啡时，用 `R1` 和精力、专注图标。靠近咖啡机时用 `△` 显示倒咖啡。
- 食物一般显示生命图标。摸猫狗可以只显示 `△` 和专注图标。
- 锁着的车辆按场景显示 `△ 撬锁` 或 `△ 克隆钥匙`，以及 `□ 砸窗`。可以显式指定，也可以让 Skill 根据车型选择或随机。
- HUD 需要品牌名时使用虚构名称，保留照片中的原包装和文字。

## 在 Codex 中使用

把完整的 `gta6-life-hud` 文件夹复制到项目的 `.agents/skills/`，或放到用户目录的 `~/.agents/skills/`。使用 `$gta6-life-hud` 调用并附上照片。 [Codex Skill 文档](https://developers.openai.com/codex/skills)

> 用 $gta6-life-hud 给这几张照片加 GTA 6 HUD。咖啡用英文，品牌编一个。车门用中文「克隆钥匙」。猫只放图标。

## 直接运行

需要 Python 3.10+。在仓库根目录执行以下命令，将 `photo.jpg` 换成你的图片。可以在示例 JSON 中调节提示位置。

```sh
python -m pip install -r requirements.txt
python scripts/life_hud.py photo.jpg examples/coffee.en.json photo-gta6-hud.png
```

支持 PNG、JPEG 和 WebP 输出。英文使用随附的 Barlow Condensed ExtraBold，中文使用系统 CJK 字体。需要指定字体时传入 `--font` 和字体文件路径。所有图层在本地合成。

从 [SKILL.md](SKILL.md) 查看 Skill 工作流，从 [场景规则](references/scenes.md) 查看完整的 JSON 字段和实机依据。

## 发布到 GitHub

在 GitHub 建立一个名为 `gta6-life-hud` 的空仓库。在本项目目录执行下列命令，将 `YOUR-ACCOUNT` 换成你的 GitHub 用户名或组织名。

```sh
git remote add origin https://github.com/YOUR-ACCOUNT/gta6-life-hud.git
git push -u origin main
```

## 许可

项目代码、文档及自行绘制的示意图采用 [MIT](LICENSE)。随附字体由 Barlow Project Authors 发布，采用 [SIL Open Font License 1.1](assets/Barlow-OFL.txt)。 [字体来源](https://github.com/google/fonts/tree/89f5431ff0db41bd2fe3f7ba21a723a01622428b/ofl/barlowcondensed)
