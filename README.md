# 切图skill

把 UI 参考图、IP 设定图或旧设计稿整理成可编辑的分层设计。常见交付物包括透明 PNG 切图、可编辑文字、原位坐标、画板预览、可导入 Figma 或 MasterGo 的 Sketch 源稿，以及可选的分层 PSD。

适用于移动端 UI、带角色插画的界面、多状态页面，以及只替换旧稿中几个元素的迭代。可复用已确认的高清原件。素材缺失时，Codex 根据 IP 设定和界面布局组织重绘或生成。画板排版、字形、坐标和切图倍率可按项目要求执行。

## 使用流程

1. **定范围。** 确认参考图、目标尺寸、需要交付的页面和状态，以及哪些图层可修改。局部改稿从最近确认的可编辑源稿开始，保留原图中其余布局和细节。
2. **分清图层。** 把背景、角色、道具、图标、控件底框、文字和选中状态独立记录。每个素材有稳定名称和坐标。普通文字保留可编辑，指定保持字形的品牌字或印章可作为独立图片。
3. **重做缺失素材。** 补出遮挡下的底图，先用代表性素材校准造型、颜色和边缘，再扩展到同类素材。组装时沿用图层清单的叠放顺序和默认显隐。
4. **单独审查初稿。** 扫描原件和最终倍率，定位透明底上的孤立像素或贴边疑点。在浅底、深底和实际 UI 底上逐件检查白边、色晕、旧底残留和错误裁切。把成品与确认参考对齐并排看，核对版式、角色、字形、颜色及状态。移开角色、图标或选中框后，检查下层完整性。记录实际看到的差异和需要修的位置。
5. **修改并复验。** 从源素材或可编辑图层修复问题，重新导出受影响的切图和预览，回看修正点及相邻图层。
6. **输出最终版。** 交付同一版本的源稿、切图和预览，附实际修正和仍待核验的差异。线上稿按平台核对画板尺寸、文字、状态、切图和目标版本。

## 换聊天继续做同一稿

在新聊天调用 Skill，并打开同一个工作区或提供上一版交付说明的路径。Skill 会从项目文件找回最近确认的参考图、源稿和图层清单，再应用本轮改动。若原图只存在于旧聊天且当前访问不到，补上原图路径或附件。

## 支持的交付方式

| 目标 | 交付物与条件 |
| --- | --- |
| 本地归档和研发交接 | 分层 Sketch、预览、透明 PNG、坐标表，按需求组合 |
| Figma | 通过官方入口导入 Sketch，或在具备远程 Figma MCP 和编辑权限时写入目标画板。线上交付后检查实际字体和切图 |
| MasterGo | 导入分层 Sketch，检查文字、图层和导出项 |
| 蓝湖 | 按项目使用 MasterGo 同步或 Photoshop 插件交付标注和切图。在线同步依赖目标项目和权限 |
| Photoshop | 可选分层 PSD，保留可编辑文字与独立图片，实际字形取决于编辑端字体 |

Figma 和蓝湖可以共用一份素材与坐标。角色、品牌图等光栅图层能独立移动和替换。需要原生矢量或可点击原型时，在请求里单独写明。图像生成、平台登录和线上上传需要对应工具与权限。

## 安装到 Codex

下载或克隆仓库，将完整的 `lanhu-ip-ui-handoff/` 文件夹复制到个人的 `~/.agents/skills/`，或复制到目标项目的 `.agents/skills/`。Windows 下的 `~` 指用户目录。安装后的文件位置例如 `.agents/skills/lanhu-ip-ui-handoff/SKILL.md`。在 Codex 中选择「切图skill」或输入 `$lanhu-ip-ui-handoff`。若列表未刷新，重启 Codex。也可以用内置 `$skill-installer` 安装，给它仓库链接和仓库内的 `lanhu-ip-ui-handoff` 路径。[Codex Skill 官方说明](https://learn.chatgpt.com/docs/build-skills)

## 使用示例

**从参考图开始**

> 用 $lanhu-ip-ui-handoff 按我提供的界面参考和角色设定制作 750×1580 的分层设计。角色、底框、图标、普通文字和选中态独立。交付 1× 透明切图、坐标表和可导入 Figma 的 Sketch，并核对浅底和深底下的杂边。

**改已有页面**

> 用 $lanhu-ip-ui-handoff 在已有可编辑稿里只替换三个奖励图标，保留原坐标、尺寸和其他图层。输出替换后的 1× 透明 PNG、预览和源稿，检查旧底残影与半透明白边。

**同时交付到两个平台**

> 用 $lanhu-ip-ui-handoff 将同一版画板交付给 Figma 和蓝湖。使用我提供的目标链接和项目，核对普通文字、默认状态和最终切图，再给我两边的版本信息。

## 本地脚本

脚本用于校验已有素材、合成或打包。生成和重绘素材由 Codex 使用可用工具另行完成。运行 Python 脚本需要 Python 3.10+ 和 Pillow，可用 `python -m pip install Pillow` 安装。PSD 需要 Node.js 及可解析的 `ag-psd`、`pngjs`。以下命令从 Skill 目录运行，把示例路径换成实际项目路径。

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

查看 [图层清单与打包规格](lanhu-ip-ui-handoff/references/handoff.md)、[素材重制与净边验收](lanhu-ip-ui-handoff/references/asset-production.md) 和 [Figma 交付流程](lanhu-ip-ui-handoff/references/figma.md)。
