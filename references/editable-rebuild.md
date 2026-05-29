# Editable PPTX rebuild notes

Use this reference by default when converting HTML decks to PPTX unless the user explicitly accepted screenshot-only output. Use it whenever the user wants editable PowerPoint output, future edits, localization, or editable text/cards/diagrams.

## What can be editable

- Text: create native text shapes.
- Cards/panels: rectangles with fill and optional line.
- Dividers/hairlines: connectors.
- Timeline nodes: small rectangles/circles plus text labels.
- Simple system diagrams: rectangles, connectors, and labels.

## What cannot be faithfully converted

- WebGL shader backgrounds.
- CSS filters/backdrop effects.
- JavaScript navigation, ESC overview, low-power toggles.
- Motion One stagger timelines.
- Arbitrary SVG internals if inserted as a picture.
- HTML layout semantics automatically; reconstruct manually.

## Suggested native deck construction pattern

Use a Python builder that calls officecli. Keep helper functions small:

```python
def shape(slide, text, x, y, w, h, fill='transparent', line='transparent', color='0A0A0A', size=18): ...
def rect(slide, x, y, w, h, fill, line='transparent'): ...
def line(slide, x, y, w, h, color='D4D4D2', width='1pt'): ...
def chrome(slide, left, right, dark=False): ...
```

Then rebuild each slide declaratively. This is faster and safer than issuing hundreds of officecli commands by hand.

## Quality checks

Run:

```bash
MSYS_NO_PATHCONV=1 officecli validate deck-editable.pptx
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx stats
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx text --max-lines 100
MSYS_NO_PATHCONV=1 officecli view deck-editable.pptx screenshot -o preview.png --start 1 --end 3 --screenshot-width 1920 --screenshot-height 1080
```

Good editable output has many text boxes and extractable words. Screenshot output has many pictures and few/no words.

## Communicating tradeoffs

Say:

> 我可以做可编辑版，但这不是自动把 HTML 反编译成 PPT 对象，而是按 HTML 的内容和视觉重新搭建。文字、卡片、线条能编辑；WebGL/JS/CSS 动效不能等价保留。
