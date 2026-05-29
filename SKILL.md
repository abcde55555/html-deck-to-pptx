---
name: html-deck-to-pptx
description: Convert HTML/web slide decks into PowerPoint .pptx. Use this skill whenever the user asks to convert an HTML presentation, webpage PPT, reveal.js deck, custom web deck, or single-file slide HTML into PPT/PPTX. Default to native editable PowerPoint rebuild from source content and visual references. Do not default to full-slide screenshots or automatic screenshot+text hybrid overlays. If the user mentions editable text, editable small images/diagrams, modifying content later, or “文字能编辑”, the output must be PowerPoint-native text/shapes/cards/lines, with validation proving text is extractable and layout preview is sane.
---

# HTML Deck to PPTX

Convert an HTML slide deck into PowerPoint while protecting the user from the most common bad outcome: a messy screenshot deck that cannot be edited.

## Default policy

Default to **native editable rebuild**. A screenshot-only PPTX or automatic hybrid overlay is allowed only when the user explicitly accepts that tradeoff and the first-slide visual QA passes.

If the prompt includes any of these signals, choose **native editable rebuild**, not screenshot-only and not automatic hybrid overlay:

- “文字能编辑 / 内容能编辑 / 后续要改 PPT”
- “小图片内容也能编辑 / 图表能编辑 / 卡片能编辑”
- “转换成真正 PPT / 不要图片糊上去”
- The user is handing off a deck for later editing, localization, business review, or design iteration.

## The three output modes

- **Native editable PPTX**: text boxes, cards, lines, and simple diagrams are PowerPoint objects. This is the default. It is a rebuild, so it approximates CSS/WebGL styling rather than perfectly preserving it.
- **Hybrid PPTX**: screenshot background plus editable overlays. This is high-risk because overlays often drift, duplicate text, or look messy unless coordinates are measured from the rendered DOM. Use only after a one-slide overlay test passes visual QA.
- **Screenshot PPTX**: fastest and closest visual snapshot, but text/shapes are not editable. Use only with explicit consent.

## Ask one decision question when priority is unclear

Ask:

> 你更想要哪种 PPTX？A 可编辑版（推荐，文字/卡片/线条能改，样式近似）；B 截图版（最像 HTML，但不可编辑）。混合版只有在我能先测通一页叠加坐标时才建议做。你不选时我默认做 A。

Do not promise “保持完全一致且可编辑”. PPTX cannot natively preserve HTML WebGL, JS navigation, ESC overview, CSS animations, or Motion One timelines.

## URL input handling

If the user gives an HTML URL rather than a local file, do not immediately batch screenshot it. First open/render one slide and verify the deck's navigation model:

- Does `?slide=N` work, or does the deck use hash routes (`#/N`), keyboard-only navigation, scroll snapping, or a framework state machine?
- Does the page need network access for fonts/assets? If fonts/images fail, screenshot output will look wrong.
- Does the first rendered screenshot show the intended slide, with all text visible and no browser/web controls?
- Can the slide count be inferred from DOM (`section.slide`, reveal.js `.slides section`, nav dots), or does it need manual confirmation?

For URL decks, prefer saving/copying the HTML and assets locally when possible, then render from the local static copy. If only the remote URL is available, do a one-slide smoke render and inspect it before rendering all pages. If the smoke render is wrong, stop and fix the URL template or deck state driver; do not produce a PPTX from broken screenshots.

## Workflow A — screenshot PPTX, only after explicit opt-in

Use this only when the user explicitly accepts a non-editable screenshot deck. If the user asked for editable text or editable diagrams, do not use this as the final deliverable. At most, create screenshots as visual references while building a native editable or hybrid PPTX.

### 1. Make a screenshot-safe static HTML copy

Many HTML decks hide animated content with CSS like `body.motion-ready [data-anim]{opacity:0}` until JS triggers a reveal. Headless screenshots often capture slides before reveal, causing missing text. Create a static export copy that forces animated elements visible.

Typical patches:

```python
html = html.replace("document.body.classList.add('motion-ready');", "/* pptx screenshot export: keep visible */")
html = html.replace("body.motion-ready [data-anim]{opacity:0}", "body.motion-ready [data-anim]{opacity:1!important;transform:none!important}")
html = html.replace("body.motion-ready [data-animate=\"pipeline\"] [data-anim]{opacity:.15}", "body.motion-ready [data-animate=\"pipeline\"] [data-anim]{opacity:1!important}")
```

Optionally hide web-only UI before screenshot:

```html
<div id="hint" style="display:none">...</div>
<div id="nav" style="display:none"></div>
```

### 2. Render each slide to PNG

Prefer an installed browser executable over approximating HTML with code. On Windows, check:

- `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`
- `C:/Program Files/Google/Chrome/Application/chrome.exe`

Use 16:9 dimensions:

```bash
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" \
  --headless=new --disable-gpu --hide-scrollbars \
  --window-size=1920,1080 --virtual-time-budget=2500 \
  --screenshot="rendered/slide-01.png" \
  "file:///ABS/PATH/index-static-for-pptx.html?slide=1"
```

If the deck uses a different slide routing pattern (`#/2`, `?page=2`, DOM index), inspect the HTML and adjust the URL or script. If no browser automation is available, say so clearly and do not claim visual verification.

### 3. Build PPTX with full-slide images

Use `officecli` when available. If using the bundled `build_screenshot_pptx.py`, it requires `--allow-noneditable-screenshot` to make the tradeoff explicit:

```bash
python scripts/build_screenshot_pptx.py rendered output-screenshot.pptx --slides 10 --allow-noneditable-screenshot
```

Manual officecli equivalent:

```bash
MSYS_NO_PATHCONV=1 officecli create output.pptx
MSYS_NO_PATHCONV=1 officecli add output.pptx / --type slide --prop layout=blank
MSYS_NO_PATHCONV=1 officecli add output.pptx '/slide[1]' --type picture \
  --prop src="rendered/slide-01.png" \
  --prop x=0 --prop y=0 --prop width=13.333in --prop height=7.5in
MSYS_NO_PATHCONV=1 officecli set output.pptx '/slide[1]' \
  --prop transition=push-left-900 --prop advanceClick=true
```

Important Git Bash note: set `MSYS_NO_PATHCONV=1`, otherwise `/` paths may be rewritten and `officecli` can fail.

### 4. Validate and preview

```bash
MSYS_NO_PATHCONV=1 officecli validate output.pptx
MSYS_NO_PATHCONV=1 officecli view output.pptx stats
MSYS_NO_PATHCONV=1 officecli view output.pptx screenshot -o preview.png --start 1 --end 3 --screenshot-width 1920 --screenshot-height 1080
MSYS_NO_PATHCONV=1 officecli watch output.pptx --port 26318
```

Check that:

- Slide count matches the HTML deck.
- No text is missing in exported preview screenshots.
- Web-only UI overlays (nav dots, keyboard hints) are hidden if inappropriate for PPT.

## Workflow B — native editable PPTX

Use when the user wants editable text, cards, lines, shapes, or “小图片内容也能编辑”.

This is a **rebuild**, not an automatic conversion. HTML/CSS cannot be reliably reverse-engineered into a semantically editable PPTX. Use the HTML as source content plus visual reference screenshots, then recreate the deck using PowerPoint-native elements. This is slower than screenshots but is the only reliable path for editable deliverables:

- Text → editable text boxes / shapes with text.
- Cards and panels → rectangles with fill colors.
- Hairlines → connectors.
- Dots/nodes → small rectangles or circles.
- Timelines/diagrams → grouped native shapes when possible.
- Icons → use simple native shapes, or insert SVG only if editability is less important.

### Native editable rebuild procedure

1. Extract slide count, titles, body text, labels, and visual groups from the HTML. Use DOM parsing or `officecli view text`-style extraction if an intermediate PPT exists.
2. Render screenshots only as visual references, not as final slide backgrounds.
3. Create a small PowerPoint builder script with helpers such as `shape()`, `rect()`, `line()`, `chrome()`, and one function per recurring layout.
4. Rebuild each slide using native objects: text boxes, rectangles, connectors, simple nodes, and optional SVG/icon pictures only where editability is not required.
5. Export a preview for the first 3 slides and inspect it before claiming completion.

### Editable rebuild principles

1. Preserve slide structure and content first, then approximate style.
2. Use one PPT slide per HTML slide.
3. Use 16:9 wide slide size (`13.333in × 7.5in` default in OfficeCLI).
4. Use simple fonts available in PowerPoint: `Arial`, `Microsoft YaHei UI`, `Noto Sans SC` if installed.
5. Use theme colors from the HTML as constants (`#002FA7`, `#FAFAF8`, `#0A0A0A`, etc.).
6. Avoid creating full-slide screenshots except as optional references.
7. Validate that `officecli view text` extracts the deck text; if it reports `Pictures: 10` and `Words: 0`, you accidentally made a screenshot deck.

### Native element examples

Text box:

```bash
MSYS_NO_PATHCONV=1 officecli add deck.pptx '/slide[1]' --type shape \
  --prop text="OpenClaw" \
  --prop x=0.75in --prop y=2.0in --prop width=8in --prop height=1in \
  --prop fill=transparent --prop line.color=transparent \
  --prop font.size=72pt --prop font.color=FFFFFF \
  --prop font.latin=Arial --prop font.ea="Microsoft YaHei UI"
```

Color card:

```bash
MSYS_NO_PATHCONV=1 officecli add deck.pptx '/slide[4]' --type shape \
  --prop shape=rect --prop x=0.75in --prop y=3.1in \
  --prop width=2.85in --prop height=3.35in \
  --prop fill=FFFFFF --prop line.color=E0E0E0 \
  --prop text="Local-first" --prop font.size=24pt --prop font.color=0A0A0A
```

Hairline:

```bash
MSYS_NO_PATHCONV=1 officecli add deck.pptx '/slide[6]' --type connector \
  --prop shape=straight --prop x=6.67in --prop y=2.75in \
  --prop width=0in --prop height=3.6in \
  --prop color=D4D4D2 --prop lineWidth=1pt
```

Slide transition:

```bash
MSYS_NO_PATHCONV=1 officecli set deck.pptx '/slide[1]' \
  --prop transition=push-left-900 --prop advanceClick=true
```

### Visual QA gate

Validation passing only means the PPTX file is structurally valid; it does not mean the deck looks right. Before reporting success:

1. Export preview images for at least slides 1-3 and one dense middle slide.
2. Inspect the preview image yourself with the Read tool or browser preview.
3. Check for these failures: duplicated text, repeated chrome/page numbers, text shifted away from its visual container, unreadable clipping, wrong slide order, missing images, web nav controls captured, or content outside the slide.
4. Review `officecli view ... text` for obvious extraction problems: repeated headings on the same slide, corrupted words (`Ye` instead of `Yes`, `A et` instead of `Asset`, ` tory` instead of `story`), or missing key slide text.
5. If any of those happen, say the conversion failed and fix it. Do not hand off a messy PPTX as successful.

For editable rebuilds, visual approximation is acceptable, but content hierarchy must be clear and all text must be readable. For hybrid/screenshot outputs, the preview must closely match the source slide before batch conversion.

### Validate editability

Run:

```bash
MSYS_NO_PATHCONV=1 officecli validate deck.pptx
MSYS_NO_PATHCONV=1 officecli view deck.pptx stats
MSYS_NO_PATHCONV=1 officecli view deck.pptx text --max-lines 100
MSYS_NO_PATHCONV=1 officecli view deck.pptx screenshot -o preview.png --start 1 --end 3 --screenshot-width 1920 --screenshot-height 1080
```

A native editable deck should show:

- Many text boxes/shapes.
- Extractable words.
- Few or zero full-slide pictures.

Hard stops:

- If the user wanted editable output and stats show `Pictures` roughly equal to slide count and `Words: 0`, the deliverable failed.
- If text extraction shows repeated slide chrome on the same page, obvious corrupted words, or missing key content, the deliverable needs cleanup before reporting success.
- If preview images show cluttered overlay text, clipped boxes, or unreadable dense slides, validation is not enough; fix the layout.

Do not report success until both structural validation and visual/text QA pass.

Example good signal:

```text
Slides: 10
Total shapes: 170
Text boxes: 170
Pictures: 0
Words: 436
```

## Workflow C — hybrid PPTX, only with verified overlay mapping

Do not automatically create screenshot-background + editable text overlays. This often creates the worst result: a screenshot background plus misaligned duplicate text. Use hybrid only when you can measure or infer reliable coordinates and prove one representative slide looks correct.

Allowed hybrid cases:

1. The HTML source has clear, stable layout data you can map to PPT coordinates (`section` dimensions, known 16:9 canvas, simple absolute/flex/grid layout).
2. You can render a background image with original text hidden or dimmed, so overlay text does not duplicate the screenshot text.
3. You can run a one-slide hybrid prototype and visually inspect/export a preview before processing all slides.
4. The user accepts that diagram internals remain screenshots unless rebuilt as native shapes.

Hybrid procedure:

1. Pick one representative dense slide.
2. Render its screenshot background.
3. Add only 3-5 editable overlays first: title, subtitle, one card, one label.
4. Export a PPTX preview image.
5. Compare visually against the source slide. If text is shifted, duplicated, clipped, wrong font size, or wrong reading order, stop. Switch to native editable rebuild.
6. Only after the prototype passes, batch the rest.

Failure condition: if a hybrid file has `Pictures` equal to slide count and hundreds of text boxes, but the preview looks cluttered or duplicated, treat it as failed. Do not report success just because validation passes.

## Common failure modes and fixes

### Missing text in PPTX screenshots

Cause: animated HTML elements were captured while hidden. Fix by creating static HTML and forcing `[data-anim]` visible before rendering.

### Styles look different in screenshot PPTX

Cause: external fonts/CDNs not loaded, low virtual time budget, browser dimensions mismatch, or web-only overlays included. Fix by increasing `--virtual-time-budget`, using 1920×1080, checking network/font availability, and hiding nav/hints.

### User complains that text is not editable

They need native editable workflow, not screenshot workflow. Rebuild with PowerPoint text boxes and shapes.

### User asks to preserve animation exactly

Explain that PPTX can preserve slide transitions and some native shape animations, but not WebGL, JS state machines, CSS animations, Motion One timelines, or ESC index behavior. Offer:

- `push-left` transitions for horizontal deck feel.
- simple fade/fly entrance animations for native shapes if needed.
- keeping the HTML deck as the primary animated version and PPTX as editable/static handoff.

### officecli path errors in Git Bash

Use:

```bash
MSYS_NO_PATHCONV=1 officecli ...
```

This prevents Git Bash from rewriting `/` to a Windows path.

## Output naming convention

When producing multiple variants, name them clearly:

- `name-screenshot.pptx` — high-fidelity non-editable.
- `name-editable.pptx` — native editable rebuild.
- `name-hybrid.pptx` — screenshot background + editable overlays.
- `preview.png` — quick visual preview.

## Final response template

When done, report the actual mode and validation evidence:

```markdown
已生成：
- 可编辑版：...
- 混合版：...（如有）
- 截图版：...（仅当你明确选择截图版时生成）
- 预览图：...
- 预览地址：...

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
- 默认交付的是可编辑/混合版；纯截图版不可编辑，只有在你明确接受时才作为最终交付。
- 可编辑版文字/卡片/线条可改，但不能 100% 复刻 WebGL/JS/CSS 动效。
- 已验证：slide count / validation / text extraction / preview.
```

If the final deliverable is screenshot-only, include a visible warning: `这是不可编辑截图版`.
