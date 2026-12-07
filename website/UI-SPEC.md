# UI spec: neighbour archetypes and CNN training errors

## Audience and job

A reader who knows machine learning, often the paper's authors or a student who has read it. Job: in one screen, see the question, what the paper showed, what we measured and how close the reproduction came; then open real training rows and check for themselves how the five-neighbour count and the softmax certainty each rate a row.

## Direction

- Product: an independent check of the paper's archetype framework on its released CIFAR-10 embeddings, plus a bench for inspecting single training rows.
- Character: patient, exact, archival.
- World: a natural history specimen drawer. Each training image is a specimen with a typed label; the paper sorts specimens by how many of their five nearest neighbours share their class, the way a curator sorts a tray by what sits next to what.
- Moment: the five-pin neighbour row of the selected case, large, with each pin named by neighbour row and class.
- Signature: the five-pin row. Filled pin for a same-class neighbour, hollow ring for another class. It appears on the saved example, on every case in the list and in the archetype legend, nowhere else.

## Type pairing

Hoefler Text (fallback Iowan Old Style, Georgia) for headings and specimen labels; Optima (fallback Candara, Segoe UI, sans-serif) for body text and controls; Menlo (fallback SF Mono, monospace) for row ids and figures, tabular numerals. Weights 400 and 600 only. Sentence case everywhere, no tracked capitals.

## Palette and contrast

Light: paper #f6f1e7, raised #fffaf0, ink #231a0e, muted ink #5c5040, hairline #cfc1a8, accent umber #5b3b0a. Dark: paper #1b160f, raised #251e15, ink #efe6d6, muted ink #c2b59f, hairline #5a4c39, accent tan #d9b77a. The accent marks training errors and the selected case only. All declared pairs are in palette.json and checked by `prt contrast` (body text at least 4.5:1, lines and pins at least 3:1).

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48. Card padding 20. Section gap 48. Measure capped at 68ch for prose.

## Layout archetype

Specimen drawer split. First screen: question and the two results on the left, the saved example's pin row on the right with one action ("Open this row in the bench"). Below: the paper half and our half side by side on wide screens, stacked on narrow ones, each under a heading naming its setting. Then the drawer bench: case list (16 rows), the evidence card, the compare picker and export, and one measured chart (training errors over rows per archetype in the 7,443-row cohort). Closed disclosures last: methods, limits, evidence labels, sources and licences.

## Signature visualisation

The five-pin row, drawn in SVG from the case's real neighbours. The chart is a plain horizontal bar chart: bar length is errors over rows, label is the count pair ("106 of 7,020"), one series, no gridlines, accent only on the bar of the selected case's archetype.

## Control states

Buttons: hairline border at rest, raised surface on hover, inset ink border when pressed (`aria-pressed`), 3px focus outline. Select: native, 44px. Disabled export never happens; export is always available once data loads.

## Motion

One user-started step-through that places the five pins one at a time, 600 ms per pin, 5 steps, then stops. Pauses on a hidden tab and on the Pause button. Under reduced motion the Play button is hidden and all five pins show at once. No other motion.

## Copy tone

Plain statements with denominators. The first screen leads with the question and the paper's result. No hype words, no exclamation marks.

## References used

1. Natural history collection labels (typed specimen labels with catalogue numbers): decided the serif label face and the row id in mono next to each case.
2. Edward Tufte, small multiples and data-ink: decided one series, no gridlines, count labels on bars instead of an axis.
3. Unslop by Damir Sokolovsky, signs.md: decided quiet chrome, one accent used only for errors and selection, sentence-case labels.
4. The paper's own Fig. 2 (per-class archetype shares): decided that archetypes are always named in the order safe, border, rare, outlier, matching the paper.
