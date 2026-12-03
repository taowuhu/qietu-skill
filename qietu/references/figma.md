# Figma 交付

Figma 与 MasterGo 使用同一份图层清单和已确认的切图。已有可编辑 Sketch 时直接复用。仅有预览或局部切图时，按主流程补齐源稿与图层清单。用户同时要 Figma 和蓝湖时，只做一次拆层和素材重制，分别验收两个交付入口。[图层清单与 Sketch 生成](handoff.md)

## 交付可导入文件

- 交付分层 `.sketch`、同尺寸预览和约定倍率的透明切图。现有生成器可用 `--visual-review` 附加视觉校对页。多个状态沿用源稿的页面、画板及状态名称。
- 从 Figma 文件首页选择 **Create → Import → From your computer**，导入后生成 Figma Design 文件。源稿已有的页面和画板分别转换为 Figma 页面和 Frame。若需要把内容放进现有文件，先导入成新文件，再将已核对的页面或画板复制到目标，或使用下方的原生写入流程。[Figma 导入 Sketch](https://help.figma.com/hc/en-us/articles/360040514273-Import-Sketch-files)
- 仅交付本地文件时，说明它是可导入的 Sketch 源稿，附导入入口和需要核对的字体。报告实际验证到的阶段。

## 直接交付 Figma 链接

1. 用户要求在线交付时，沿用其指定的 Figma Design 文件和页面。新建 Figma Design 文件时用 `figma-create-new-file`。编辑已有文件时先定位目标节点。可用官方 Sketch 导入的新文件满足目标时优先复用源稿。若需写入指定文件或需要原生节点，使用连接到远程 Figma MCP 的 `figma-use`、`figma-generate-design` 和各工具当前说明。建立文件会话并沿用返回的会话 ID。遵循目标文件的编辑权限和分享范围。[Figma 写入画布](https://developers.figma.com/docs/figma-mcp-server/write-to-canvas/)
2. 按图层清单搭建原生 Frame、分组、文本和图像层。Frame 取逻辑宽高。物理像素的坐标、尺寸、字号除以 `source_scale`。图层按从底到顶放置。嵌套分组使用相对于父级的坐标，维持画板上的全局位置。还原截图时保留固定坐标与重叠关系。选中边框、勾选和红点按原状态保留独立图层与显隐。
3. 普通文字用 Figma 文本节点，核对字体家族、字重、字号、文字框与基线。Figma 可用字体与本机或 MasterGo 可能不同，缺失时标明替代及受影响的图层，保留原字形的校对图。品牌字和角色沿用已确认的独立透明图。复用目标文件中相同的图片填充，需加入的 PNG 用 `upload_assets` 按图层 key 对应到节点，保留透明边缘。已有矢量源件时可作为独立矢量层导入。[Figma MCP 图片与矢量工具](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/#upload_assets)
4. 局部改稿按已确认的目标节点更新。每批写入记录源图层 key 与 Figma 节点 ID。恢复中断任务时先核对已有画板、图层和填充，再补写缺失部分。在线导入或写入不可用时，仍交付可导入 Sketch、预览和切图，说明当前进度及实际原因。

## 验收

- 在 Figma 对照已确认的本地预览，核对 Frame 宽高、页面及状态数量、层级、位置、裁切和默认显隐。检查真实文本节点、透明图边缘及同倍率的切图位置。涉及线上交付时抽查平台实际导出的透明 PNG，并按 [净边验收](asset-production.md#自动扫描与返工) 检查边缘。移开一个代表性的角色或选中态，确认下层完整。
- 给出已核验的文件或画板链接，附发现的字体替代、位置偏差和需要复核的项目。若同时交付蓝湖，分别记录 Figma 画板与蓝湖项目对应的版本。
