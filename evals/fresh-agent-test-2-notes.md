# Fresh agent test 2 notes

Input prompt: convert `D:\work\Code\cctest\writeppt\ACM-ppt\index.html` using only `html-deck-to-pptx` skill path into native editable PPTX.

Output inspected:

- `D:\work\Code\cctest\writeppt\ACM-ppt\fresh-agent-test-2\ACM-ppt-editable-fresh-2.pptx`
- Validation: passed
- Slides: 24
- Total shapes/text boxes: 460
- Pictures: 0
- Words: 866

Good:

- Fresh agent again avoided screenshot-only and automatic hybrid output.
- PPTX is native editable with no full-slide pictures.
- Text extraction no longer contains known bad patterns from iteration 1:
  - `Ye  →`: 0
  - `A et`: 0
  - ` tory`: 0
  - repeated `15 / 24 ACM-3 15 / 24`: 0
  - repeated `24 / 24 CLOSING 24 / 24`: 0
- Builder script explicitly special-cased `acm3` and `closing` to avoid duplicate chrome.

Remaining caveat:

- Preview PNGs were generated for slides 1-3, 9-10, 15, and 24. The current harness did not expose their visual contents inline, so final human visual review is still recommended before treating the deck as design-complete.

Conclusion:

- The updated skill now reliably pushes fresh agents toward native editable rebuilds rather than screenshot-only or automatic hybrid overlays.
- The added text QA rules helped catch and prevent repeated chrome/page label issues.
