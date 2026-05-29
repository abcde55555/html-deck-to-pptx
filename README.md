# HTML Deck to PPTX

把 HTML / Web 幻灯片转换成 PowerPoint `.pptx` 的 Claude Code skill。

这个 skill 的核心目标不是“无脑截图”，而是在用户需要后续编辑时，优先交付 **PowerPoint 原生可编辑对象**：文字框、卡片、线条、简单图形和流程结构。

## 适用场景

当用户提出以下需求时使用本 skill：

- 将 HTML presentation / webpage PPT / reveal.js deck / 单文件 HTML slide 转成 `.pptx`
- 网页 PPT 转 PowerPoint
- 希望文字、卡片、流程图、线条后续能在 PowerPoint 中修改
- 希望保留 HTML 视觉风格，同时交付可编辑版本
- 只需要放映、可接受不可编辑截图版的快速导出

## 默认策略

默认选择：**Native editable PPTX rebuild（原生可编辑重建）**。

也就是说，本 skill 默认不会把整页 HTML 截图糊进 PPT，而是把 HTML 内容和视觉参考重建为 PPT 原生对象。

如果用户说过这些意思，必须优先做可编辑版：

- “文字能编辑”
- “内容能编辑”
- “后续要改 PPT”
- “小图片 / 图表 / 卡片也能编辑”
- “不要只是截图糊进去”
- “转换成真正 PPT”

> 注意：HTML/CSS/JS/WebGL 动效无法 100% 原样反编译成 PowerPoint 对象。可编辑版会尽量保留内容层级和视觉风格，但不是像素级完全一致。

## 三种输出模式

### 1. Native editable PPTX（默认推荐）

使用 PowerPoint 原生元素重建：

- 文本 → text box / shape text
- 卡片、面板 → rectangle shapes
- 分割线、连接线 → connectors
- 节点、圆点 → circles / small rectangles
- 简单流程图 → shapes + connectors

优点：文字和结构可编辑，适合商务汇报、翻译、本地化、二次修改。

限制：不能完整保留 WebGL、CSS 动画、JS 导航、复杂 shader、Motion One timeline 等网页特性。

### 2. Screenshot PPTX（仅在用户明确接受不可编辑时使用）

把每页 HTML 渲染成 PNG，再作为整页图片插入 PPT。

优点：最快，视觉最接近网页截图。

限制：文字、图表、卡片都不可编辑。

本 skill 的截图构建脚本默认会拒绝生成不可编辑 PPT，除非显式传入：

```bash
--allow-noneditable-screenshot
```

### 3. Hybrid PPTX（谨慎使用）

截图背景 + 可编辑文字叠加。

仅在坐标映射可靠、且一页原型经过视觉 QA 后才建议使用。否则很容易出现：文字重复、错位、叠加混乱、背景文字和可编辑文字打架。

## 典型工作流

### 工作流 A：可编辑版重建

1. 分析 HTML：提取 slide 数量、标题、正文、标签、卡片、流程结构。
2. 渲染截图作为视觉参考，而不是最终背景。
3. 编写 PPT builder 脚本，用 `officecli` 创建 PPT 原生元素。
4. 每一页按布局重建：文字框、矩形、线条、节点、简单图示。
5. 导出前几页预览图并检查排版。
6. 运行结构验证、文字抽取、截图预览。

验证命令示例：

```bash
MSYS_NO_PATHCONV=1 officecli validate deck-editable.pptx
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx stats
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx text --max-lines 100
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx screenshot -o preview.png --start 1 --end 3 --screenshot-width 1920 --screenshot-height 1080
```

可编辑版的良好信号通常是：

```text
Slides: 10
Total shapes: 170
Text boxes: 170
Pictures: 0
Words: 436
```

如果 `Pictures` 接近 slide 数量且 `Words: 0`，说明做成了不可编辑截图版，不符合“可编辑”需求。

### 工作流 B：截图版导出

仅当用户明确接受“不可编辑截图版”时使用。

1. 先制作适合截图的静态 HTML 副本，避免动画元素处于隐藏状态。
2. 用 Edge / Chrome headless 渲染每页 PNG。
3. 用 `officecli` 把 PNG 插入 PPT。
4. 验证 PPTX，并导出预览图检查是否缺字、错页、露出网页导航控件。

渲染截图：

```bash
python scripts/render_html_slides.py index-static.html rendered --slides 10
```

或指定 URL 模板：

```bash
python scripts/render_html_slides.py index-static.html rendered \
  --slides 10 \
  --url-template 'file:///ABS/PATH/index-static.html?slide={n}'
```

生成截图 PPTX：

```bash
python scripts/build_screenshot_pptx.py rendered output-screenshot.pptx \
  --slides 10 \
  --allow-noneditable-screenshot
```

### 工作流 C：URL 网页 deck

如果用户提供的是 URL，不要直接批量截图。

先验证：

- `?slide=N` 是否有效？还是使用 `#/N`、键盘导航、scroll snap、状态机？
- 字体、图片、外部资源是否能加载？
- 第一页截图是否正确？是否露出了浏览器控件或网页导航？
- slide 数量能否从 DOM 推断？

如果 URL smoke render 不正确，先修 URL 模板或 deck driver，不要继续生成错误 PPTX。

## 脚本说明

### `scripts/render_html_slides.py`

使用 Edge / Chrome headless 把 HTML slide deck 渲染为 PNG。

主要参数：

- `html`：HTML 文件路径
- `outdir`：输出 PNG 目录
- `--slides`：slide 数量，必填
- `--browser`：手动指定 Edge / Chrome 路径
- `--url-template`：自定义 slide URL 模板，使用 `{n}` 表示 1-based 页码
- `--width` / `--height`：截图尺寸，默认 `1920x1080`
- `--budget`：浏览器 virtual time budget，默认 `2500ms`

### `scripts/build_screenshot_pptx.py`

把 `slide-01.png`、`slide-02.png` 等整页截图插入 PPTX。

该脚本会强制要求 `--allow-noneditable-screenshot`，避免误把不可编辑截图版当成可编辑交付。

## 常见问题

### 为什么不默认做截图版？

因为很多用户说“转 PPT”时，真实需求是“后续能改文字和内容”。截图版看起来像 PPT，但实际只是图片，无法编辑。

### 可编辑版能和 HTML 完全一样吗？

不能保证完全一致。PowerPoint 不能原生保留任意 HTML/CSS/JS/WebGL/动画状态。可编辑版会优先保证内容完整、层级清晰、可读、可修改，并尽量贴近原视觉。

### 混合版是不是两全其美？

不一定。混合版最容易失败：背景已有文字，又叠加一层可编辑文字，会产生重复和错位。只有在能可靠隐藏背景文字或精确映射坐标，并通过一页视觉测试后才使用。

### Git Bash 下 `officecli` 路径报错怎么办？

使用：

```bash
MSYS_NO_PATHCONV=1 officecli ...
```

避免 Git Bash 把 `/slide[1]` 等路径错误转换成 Windows 路径。

## 建议的最终汇报格式

完成转换后，应明确说明交付模式和验证结果：

```markdown
已生成：
- 可编辑版：...
- 截图版：...（仅当你明确选择不可编辑截图版时）
- 预览图：...

可编辑性验证：
- Slides: ...
- Text boxes/shapes: ...
- Pictures: ...
- Words: ...

视觉 QA：
- 已导出并检查预览：...
- 检查页码：...
- 是否有错位/重复/缺字：...

说明：
- 可编辑版文字、卡片、线条可改。
- 不能 100% 复刻 WebGL/JS/CSS 动效。
```

## 目录结构

```text
html-deck-to-pptx/
├── SKILL.md
├── README.md
├── scripts/
│   ├── render_html_slides.py
│   └── build_screenshot_pptx.py
├── references/
│   └── editable-rebuild.md
└── evals/
    └── evals.json
```

## License

未指定。请根据仓库用途补充合适的许可证。
