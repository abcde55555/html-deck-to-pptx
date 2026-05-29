# Fresh agent test notes

Input prompt: convert `D:\work\Code\cctest\writeppt\ACM-ppt\index.html` using only `html-deck-to-pptx` skill path into native editable PPTX.

Output inspected:

- `D:\work\Code\cctest\writeppt\ACM-ppt\fresh-agent-test\ACM-ppt-editable-fresh.pptx`
- Validation: passed
- Slides: 24
- Total shapes/text boxes: 464
- Pictures: 0
- Words: 874

Good:

- Fresh agent avoided screenshot-only and automatic hybrid output.
- PPTX is structurally native editable with no full-slide pictures.
- Text is extractable and slide count matches source deck.

Issues found from independent text extraction:

- Some repeated slide chrome/page labels, e.g. slide 15 and slide 24 include duplicated `15 / 24 ACM-3` / `24 / 24 CLOSING`.
- Need text QA beyond stats: repeated headings/chrome and corrupted words must be treated as cleanup issues.
- Preview images exist, but future tests should require actual visual inspection of dense slides, not just file dimensions.

Skill updates made:

- Hybrid overlay demoted to verified-prototype-only.
- Default is native editable rebuild.
- Visual QA gate now includes repeated chrome/page numbers and text extraction corruption checks.
