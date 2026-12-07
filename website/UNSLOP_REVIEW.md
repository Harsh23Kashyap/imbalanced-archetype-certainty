# Unslop review

Signs list: Unslop by Damir Sokolovsky, references/signs.md, CC BY 4.0, commit 620163e. Screenshots reviewed as images: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png, qa/screenshots/phone-text-250.png (3 of 3 allowed).

## Audit, first QA pass

- Surfaces and color: one paper surface and one raised surface from a warm neutral ramp, no gradients, glows or blobs. The accent (umber) appeared only on buttons and the selected case, so the saved example did not show that row 67 is a training error. Fixed: a quiet "training error" tag in the accent beside the case title, on the saved example and in the bench.
- Type: headings in Hoefler Text at weight 400, no tracked capitals, figures in Menlo. No sign found.
- Icons: none; the five-pin row is the only glyph. No sign found.
- Spacing: steps of 4, 8, 12, 16, 20, 24, 32, 48. No sign found.
- Copy: the bench rule line read "picked by a fixed rule: Rule: ..." with the word doubled. Fixed by printing the rule once.
- Components: one chart, one series, count labels instead of an axis, accent only on the selected case's archetype bar. No sign found.
- Layout: asymmetric split on the first screen, one primary action. No sign found.
- Motion: one user-started, finite pin step-through; hidden under reduced motion. No sign found.
- Enlarged text: at 200% (tablet) and 250% (phone) the label and value lists kept two columns, because a rem media query does not respond to a root font-size change, and the values were squeezed to a few words per line. Fixed: these lists now always read label above value.

## After the fixes

QA was rerun after these changes (qa/qa-report.json). Not reviewed again as images, to stay within the 3-screenshot limit.

## Humanizer pass on the site copy

Read against the humanizer patterns (hype words, rhetorical openers, triads, hedging stacks, em or en dashes). No pattern found; no fact or number changed.
