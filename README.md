# 切图skill

把 UI 参考图还原成可编辑分层稿。按原图坐标组装，逐件检查杂边，修正并复验后输出透明 PNG、坐标表和预览。

[快速安装](#快速安装) · [看净边对比](#净边审查前后) · [不用 Codex 怎么做](#不用-codex-怎么做) · [下载样例 ZIP](https://raw.githubusercontent.com/taowuhu/qietu-skill/main/examples/moss-and-tea/moss-and-tea.zip)

![原创茶饮界面左侧为平面参考图，中间为按图层清单合成的预览，右侧展示茶杯透明切图和独立图层](examples/moss-and-tea/overview.png)

**Moss & Tea 原创公开样例**。360 × 624 画板，包含 11 个独立图层，其中 7 个是可编辑文字。ZIP 内有原参考图、分层 Sketch、透明素材、坐标表和可复跑的图层清单。

## 快速安装

在 Codex 聊天里发送

```text
$skill-installer 请安装 https://github.com/taowuhu/qietu-skill/tree/main/qietu
```

装好后附上你的参考图，发送

```text
用 $qietu 按这张原图拆层。保留布局、文字和角色细节，审查初稿并修正杂边，复验后输出分层 Sketch、透明切图和坐标表。
```

手动安装也可以。下载完整的 `qietu/` 文件夹，复制到项目的 `.agents/skills/` 或个人的 `~/.agents/skills/`。安装后在 Codex 选择「切图skill」或输入 `$qietu`。如果列表没有刷新，重启 Codex。[Codex Skill 官方说明](https://learn.chatgpt.com/docs/build-skills)

## 净边审查前后

![茶杯把手在深色和浅色底上的放大对比，左侧可见孤立白点和轮廓白边，右侧为修复后](examples/moss-and-tea/edge-review.png)

样例故意在茶杯把手加入 4 个孤立像素和一处贴着轮廓的白边。扫描报告检出孤立像素，贴着轮廓的白边通过目检发现。替换为干净素材并复验后，重新合成的预览与已确认的参考 PNG 逐像素一致。这个案例使用原创素材验证修边和分层流程。

<details>
<summary>下载并复跑样例</summary>

下载 [Moss & Tea 样例 ZIP](https://raw.githubusercontent.com/taowuhu/qietu-skill/main/examples/moss-and-tea/moss-and-tea.zip)，解压到仓库根目录，让 `moss-and-tea/` 与 `qietu/` 并排。安装 Python 3.10+ 和 Pillow 后，在仓库根目录运行。

```sh
python qietu/scripts/edge_audit.py moss-and-tea/review/teacup-before.png moss-and-tea/review/recheck-before.json
python qietu/scripts/edge_audit.py moss-and-tea/design.json moss-and-tea/review/recheck-after.json
python qietu/scripts/handoff.py compose moss-and-tea/design.json moss-and-tea/recheck --expected moss-and-tea/reference.png
python qietu/scripts/handoff.py sketch moss-and-tea/design.json moss-and-tea/recheck/moss-and-tea.sketch --visual-review
```

也可以直接打开 ZIP 内的 `output/moss-and-tea.sketch` 查看源稿及视觉校对页。

</details>

## 使用流程

1. **定范围。** 确认参考图、目标尺寸、需要交付的页面和状态，以及哪些图层可修改。局部改稿从最近确认的可编辑源稿开始，保留原图中其余布局和细节。
2. **分清图层。** 把背景、角色、道具、图标、控件底框、文字和选中状态独立记录。每个素材有稳定名称和坐标。普通文字保留可编辑，指定保持字形的品牌字或印章可作为独立图片。
3. **重做缺失素材。** 补出遮挡下的底图，先用代表性素材校准造型、颜色和边缘，再扩展到同类素材。组装时沿用图层清单的叠放顺序和默认显隐。
4. **单独审查初稿。** 扫描原件和最终倍率，定位透明底上的孤立像素或贴边疑点。在浅底、深底和实际 UI 底上逐件检查白边、色晕、旧底残留和错误裁切。把成品与确认参考对齐并排看，核对版式、角色、字形、颜色及状态。移开角色、图标或选中框后，检查下层完整性。记录实际看到的差异和需要修的位置。
5. **修改并复验。** 从源素材或可编辑图层修复问题，重新导出受影响的切图和预览，回看修正点及相邻图层。
6. **输出最终版。** 交付同一版本的源稿、切图和预览，附实际修正和仍待核验的差异。线上稿按平台核对画板尺寸、文字、状态、切图和目标版本。

## 支持的交付方式

| 目标 | 交付物与条件 |
| --- | --- |
| 本地归档和研发交接 | 分层 Sketch、预览、透明 PNG、坐标表，按需求组合 |
| Figma | 通过官方入口导入 Sketch，或在具备远程 Figma MCP 和编辑权限时写入目标画板。线上交付后检查实际字体和切图 |
| MasterGo | 导入分层 Sketch，检查文字、图层和导出项 |
| 蓝湖 | 按项目使用 MasterGo 同步或 Photoshop 插件交付标注和切图。在线同步依赖目标项目和权限 |
| Photoshop | 可选分层 PSD，保留可编辑文字与独立图片，实际字形取决于编辑端字体 |

Figma 和蓝湖可以共用一份素材与坐标。角色、品牌图等光栅图层能独立移动和替换。需要原生矢量或可点击原型时，在请求里单独写明。图像生成、平台登录和线上上传需要对应工具与权限。

## 不用 Codex 怎么做

可以用自己熟悉的生图工具出素材，再让支持 Agent Skills 的 Agent 执行后半段，也可以自己运行本地脚本。

- **用其他 Agent。** 下载完整的 `qietu/` 文件夹。Claude Code 可把它放到项目的 `.claude/skills/`，通过 `/qietu` 调用。也可以让支持读取本地文件和执行命令的 Agent 直接读 `SKILL.md`，附上参考图、已生成的 PNG 和项目路径。
- **只用生图工具。** 在支持参考图编辑的工具中提供现有 UI 图和 IP 设定，按层导出单件 PNG。没有 Agent 时可以手动写图层清单并运行下方命令，或在设计编辑器里按坐标组装。

### 从外部出图到交付

1. **定参考与出图范围。** 用界面图确定位置、尺寸和叠放。角色与道具的造型、配色优先从清晰原件或 IP 设定取样。可以直接复用的素材继续用原件，只让模型补绘缺失或需要修改的部件。每次让模型出一个部件，并在提示里写清原图特征、尺寸、留白和透明要求。
2. **确认透明和净边。** 检查 PNG 的 Alpha 通道。工具只能出实底图时，用蒙版或路径去底，保留原有描边、抗锯齿与阴影。用浅底、深底和实际界面底检查白边、色晕、残影和误裁切。定位疑点可用 `edge_audit.py`。
3. **按原位合成初稿。** 把单件 PNG 的路径、坐标、叠放顺序、显示状态和倍率填到 `design.json`。在编辑器中重建普通文字，或按清单填文字元数据生成可编辑文字层。手工打包可参照下方最小清单。
4. **按原图审查并修改。** 初稿预览和原图同尺寸并排，必要时叠图。检查比例、位置、字形、角色细节、颜色、状态和边缘。修源素材或图层，重新导出受影响的文件，再复验原图差异和最终尺寸下的杂边。
5. **交付同一最终版。** 提供分层 Sketch、透明 PNG、坐标表和预览，按需生成 PSD。Sketch 可导入 Figma 或 MasterGo，线上交付按目标平台操作并核对。

对照 [外部出图提示示例和回填细节](qietu/references/asset-production.md#外部生图与素材回填)。

## 换聊天继续改稿

在新聊天调用 `$qietu`，并打开同一个工作区或给出交付说明路径。Skill 会从项目文件找回确认过的参考图、源稿和图层清单，再应用本轮改动。原图只存在于旧聊天且当前无法访问时，补上原图路径或附件。

<details>
<summary>其他提示词示例</summary>

**从参考图开始**

> 用 $qietu 按我提供的界面参考和角色设定制作 750×1580 的分层设计。角色、底框、图标、普通文字和选中态独立。交付 1× 透明切图、坐标表和可导入 Figma 的 Sketch，并核对浅底和深底下的杂边。

**改已有页面**

> 用 $qietu 在已有可编辑稿里只替换三个奖励图标，保留原坐标、尺寸和其他图层。输出替换后的 1× 透明 PNG、预览和源稿，检查旧底残影与半透明白边。

**同时交付到两个平台**

> 用 $qietu 将同一版画板交付给 Figma 和蓝湖。使用我提供的目标链接和项目，核对普通文字、默认状态和最终切图，再给我两边的版本信息。

</details>

<details>
<summary>本地脚本、依赖和图层清单格式</summary>

脚本读本地 PNG 和图层清单。素材可以来自任意生图工具或用户提供的原件。运行 Python 脚本需要 Python 3.10+ 和 Pillow，可用 `python -m pip install Pillow` 安装。PSD 需要 Node.js 及可解析的 `ag-psd`、`pngjs`。以下是单个图层的最小清单。将它保存为 `design.json`，把整理好的 PNG 放到清单所在目录下的 `assets/icon.png`。X、Y 指 PNG 左上角在画板上的位置。源素材为 1× 时使用 1× 坐标，为 2× 时将画板逻辑坐标乘 2。完整的分组、状态和文字示例见 [图层清单规格](qietu/references/handoff.md)。

```json
{
  "title": "奖励页",
  "width": 320,
  "height": 480,
  "source_scale": 1,
  "export_scales": [1],
  "layers": [
    {"key": "reward_star", "label": "奖励星星", "path": "assets/icon.png", "x": 96, "y": 176}
  ]
}
```

从 Skill 目录运行以下命令，把路径换成项目实际位置。扫描最终切图前，先准备实际交付尺寸的 PNG 目录。合成命令会生成预览和坐标表。

```sh
python scripts/edge_audit.py design.json review/source-edges.json
python scripts/edge_audit.py output/cuts-1x review/export-edges.json
python scripts/handoff.py compose design.json output
python scripts/handoff.py sketch design.json output/design.sketch --visual-review
node scripts/psd.cjs design.json output/preview.png output/design.psd
```

- `edge_audit.py` 接收图层清单、PNG 目录或单个 PNG，输出 JSON 检查报告，保留原图。报告覆盖孤立像素、贴边、完全透明和完全不透明。连在轮廓上的白边、成团碎屑或色晕仍须目检。
- `handoff.py compose` 读取已准备好的 PNG 与图层清单，生成合成预览和切图坐标表。
- `handoff.py sketch` 生成分层 Sketch，`--visual-review` 附加用于视觉对照的一页。坐标和图层结构由清单决定。
- `psd.cjs` 用同一份清单和预览生成分层 PSD。

查看 [图层清单与打包规格](qietu/references/handoff.md)、[素材重制与净边验收](qietu/references/asset-production.md) 和 [Figma 交付流程](qietu/references/figma.md)。

</details>
