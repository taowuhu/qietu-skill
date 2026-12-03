# 打包与上线

## 文件、清单与复位

常用交付为可编辑 Sketch（导入 Figma Design 或 MasterGo）、分层 PSD、透明切图、整页预览和坐标表，按需求组合。将最新版装入单独目录并保留上一版。若做两份稿，可编辑页用于修改，视觉校对页用于保留精确字形和图片效果。

脚本读取一个 JSON 对象，其中 width、height 是逻辑画板尺寸，source_scale 默认 2。layers 按**从底到顶**顺序排列。所有 x、y、PNG 像素尺寸和文本元数据用 source_scale 指定的物理像素。分组可含 visible: false 表示默认隐藏，其下切图仍在交付中。文件路径相对于 manifest 所在目录，可用参数指定另一个资产目录。每层的 key 是稳定且唯一的标识，独立于显示文字。

    {
      "title": "养成首页",
      "width": 941,
      "height": 1672,
      "source_scale": 2,
      "export_scales": [1, 2],
      "layers": [
        {"key": "garden", "label": "庭院", "path": "切图/01/garden.png", "x": 0, "y": 462},
        {"label": "选中态", "visible": false, "children": [
          {"key": "selected", "label": "选中绿框", "path": "切图/07/selected.png", "x": 222, "y": 2412}
        ]},
        {"key": "label", "label": "投喂", "path": "切图/06/feed_label.png", "x": 278, "y": 2104,
          "text": {"value": "投喂", "font": "KaiTi", "size": 72, "color": [77,45,29],
                   "x": 278, "baseline": 2173, "layout": {"x": 278, "y": 2100, "w": 166, "h": 90}}}
      ]
    }

图层对象的 path 指向该文字图层的 PNG 预览。text.value 等元数据为 Sketch 和 PSD 保存可编辑文本。整图字标用普通 PNG 层。layout 可选，为 Sketch 文本框校准位置。需要原生路径或交互时，在设计编辑器内完成并验收。脚本合成和输出文件，素材生成、图像检查和上线操作由对应工具完成。

## 本地工具

Python 3.10+ 与 Pillow 用于合成和生成 Sketch。Node.js 及 ag-psd、pngjs 用于可选的 PSD 写入。使用当前环境或任务临时依赖目录。

    python scripts/handoff.py compose design.json output
    python scripts/handoff.py compose design.json output --expected approved-composite.png
    python scripts/handoff.py sketch design.json output/design.sketch --visual-review
    node scripts/psd.cjs design.json output/preview.png output/design.psd

- compose 生成 preview.png 和 slice-positions.csv。预览不一致时返回失败。基准 PNG 必须是同尺寸的已确认合成稿，不能用尚未重制素材的参考截图来做逐像素判定。
- --visual-review 为 Sketch 另建一页，使用切图逐层合成视觉基准。实际视觉保真可在这页对比排版和文字。先选可编辑页核对真正的文字图层。字体替代会改变实际显示，需在导入端检查字号、字形和位置。
- 可把 Node 依赖安装在临时任务目录后用 NODE_PATH 指向它的 node_modules。可选最后一个 positional 参数指定资产根目录。
- 交付前按 [净边验收](asset-production.md#自动扫描与返工) 扫描原件和最终倍率的切图，并查看透明素材和正常缩放的整页，复读源文件确认图层数量、类型、位置、默认显隐及切图。局部改动可再比对原有资产清单。归档时只放必要源文件、切图、预览和说明。

## 续改记录

在现有交付说明中标出最近确认的版本、对应界面和状态、参考图或 IP 设定、可编辑源稿、图层清单、切图目录和成品预览。路径尽量相对于项目。已有在线稿时记录页面或画板链接。记录本轮改动、初稿审查发现的问题、实际修正及复验结果、净边验收倍率和待核验项。标明交付预览、切图和源稿所对应的同一最终版本。只有用户确认的版本才能记为已确认。共享文件中的记录应足够在新聊天里找回基准。

## 打开、编辑、交付

- **蓝湖查看**。已上传的整页 PNG 可在设计项目中打开。整页图适合预览，分层源稿另外随交付保留。
- **Figma 编辑**。使用同一份 Sketch 导入或按图层清单写入指定 Figma Design 文件。读 [Figma 交付](figma.md)。
- **MasterGo 编辑**。在工作台导入 Sketch。打开可编辑页，核对实际存在的文字、独立图层和导出项。需要蓝湖研发交付时，使用官方同步入口并选择用户指定项目。核对线上版本以及切图可用性。 [Sketch 导入](https://mastergo.com/help/getting-started/sketch-migration.html) · [MasterGo 同步蓝湖](https://mastergo.com/blog/65)
- **Photoshop 编辑**。打开 PSD，按需通过蓝湖 Photoshop 插件标记切图和上传画板。 [蓝湖 Photoshop 插件](https://lanhuapp.com/ps)
- 用户要求后台时，优先用已授权连接或可证明不抢焦点的浏览器操作。后台不可用时，提供已验证的本地源稿与预览，并准确区分线上已完成的版本和待处理的同步。已有团队项目优先沿用。上传前确认目标项目实际可用，不更改分享范围。


