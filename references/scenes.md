# PS5 scenes and plan format

Each scene describes a visible interaction. The labels and placement adapt that interaction to a photo. Buttons follow PS5 retail gameplay.

| Scene | Default HUD | When to use |
| --- | --- | --- |
| `food_ground` | △ 粉心 食物 / FOOD | Food available to pick up. Use a specific item label when known. |
| `food_held` | R1 粉心 食用 / EAT | Food already in hand. |
| `coffee_machine` | △ 闪电 紫眼 倒咖啡 / POUR COFFEE | At a coffee machine or equivalent pour interaction. |
| `coffee_held` | R1 闪电 紫眼 饮用 / DRINK | Coffee already in hand. |
| `energy_drink_held` | R1 闪电 紫眼 饮用 / DRINK | A held energy drink or a soda modeled on the documented drinks with both buffs. |
| `water_held` | R1 闪电 紫眼 饮用 / DRINK | Based on bottled water with both buffs in PS5 footage. |
| `pet` | △ 紫眼 | A friendly cat or dog ready to be petted. Add 抚摸 / PET if needed. |
| `vehicle_locked` | △ 撬锁 / SLIM JIM or 克隆钥匙 / CLONE KEY, with □ 砸窗 / SMASH WINDOW | Vehicle type and tool availability determine the first row. A red shield marks a possible alarm. |
| `vehicle_unlocked` | △ 上车 / ENTER VEHICLE | A vehicle ready to enter. |
| `pickup` | △ 拾取 / PICK UP | A prop where a simple pickup prompt fits. |
| `waink_scan` | WAiNK scan marker | A vehicle, landmark, sign, sculpture, or other subject the user wants to depict as scannable. |
| `waink_reticle` | WAiNK camera reticle | Aim the four white corners and six-petal center mark at the scan target. |

Pink hearts represent Health. Mint lightning bolts represent Stamina. Purple eyes represent Focus. Typical food gives Health. Some protein bars give Health and Stamina. Coffee, the documented energy soda and bottled water give Stamina and Focus. Petting gives Focus. [Rockstar gameplay overview](https://www.rockstargames.com/VI/an-extended-look) · [PS5 coffee and food screenshots](https://allthings.how/gta-6-bayside-apartments-safehouse/) · [Bottled water and soda playthrough](https://gitm.gg/guides/gta-6-eating/) · [Petting and Focus screenshots](https://www.theleonida.com/guides/gta-6-steal-vehicles-for-moses-walkthrough)

The PS5 retail prompts use square for smashing a window. Some pre-release footage used circle. Available actions depend on the vehicle and player state. [Retail vehicle screenshots](https://allthings.how/gta-6-key-cloner-how-to-get/) · [In-game PS5 help screenshots](https://allthings.how/gta-6-how-to-hotwire-car/)

WAiNK (AI爽窥) marks scannable objects with a starburst. The in-game phone scanner uses R1 on PS5. The photo overlay uses a redraw of the pink-and-blue WAiNK badge from the in-game help and can place an R1 prompt beside it. [Scan marker reference](https://www.powerpyx.com/gta-6-all-waink-scan-locations/) · [In-game badge and scanner screenshots](https://allthings.how/gta-6-waink-app-explained-how-to-open-scan-locations/)

The white aiming brackets and six-petal center mark are based on the ready-to-scan state. [Vehicle scan screenshot](https://sunsetguides.com/gta-6/guides/scan-vehicle-waink-it/)

## JSON plan

The root has `language` (`en` or `zh`), an optional integer `seed`, and a nonempty `targets` array. Direct script use defaults to English. Set a seed to repeat the same random choice for an unspecified vehicle type.

Each target takes `scene`. Coordinates `x` and `y` range from 0 to 1 and use the image after EXIF orientation correction. For interaction rows, both coordinates are required and anchor the top of the group. Set `align` to `left`, `center` (default), or `right`. Adjust `scale` from 0.25 to 3 (default 1).

- `label` sets the displayed text. An empty string gives an icon-only hint. On a locked car it changes the first displayed row.
- `fictional_brand` sets a branded item's label in the selected language. For example, use `BAD HABIT BREW` or `坏习惯咖啡` for the HUD on a held cup. An explicit `label` takes precedence.
- Food accepts `food_variant` as `regular` or `protein_bar`.
- `waink_scan` accepts `show_prompt` (default `false`). Turn it on to add `R1` and the `AI爽窥` / `WAINK IT` label. `label` can set custom text alongside the marker in either mode.
- `waink_reticle` accepts `x`, `y`, and `scale`. The position anchors the center of the brackets, with `x` and `y` both defaulting to `0.5`. The visible brackets span about 6% of the shorter edge at the default scale.
- Locked cars accept `variant` as `auto`, `slim_jim`, `clone_key`, or `smash_only`. In `auto`, use `vehicle_type` as `older` or `keyless` if established. The `unknown` default can pick either variant. With `tool_available: false`, a clone prompt is dimmed and a slim-jim prompt is omitted. With `alarm: true`, the square row gets a red shield. Tool availability defaults to true and the alarm defaults to false.

Adjust the coordinates in either sample to your photo. [English coffee plan](../examples/coffee.en.json) · [Chinese vehicle plan](../examples/vehicle.zh.json)
