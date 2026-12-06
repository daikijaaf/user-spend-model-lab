# Changes

## 2026-12-06: Initial build (version 1.0)

Built user-spend-model-lab from scratch: a taxonomy of user purchasing
(what was bought / where and through which channel / how the time goes),
a synthetic dataset, a rule-based classifier, a gold evaluation, and a
monthly model with an xlsx workbook.

Measured at build time:

- Taxonomy: 9 axis A categories (incl. unclassified), 6 axis B categories
- Dataset: 338 synthetic records (3 personas x 3 months, fixed seed)
- Gold: 60 records; accuracy axis A 1.000, axis B 1.000, both 1.000
- Full-dataset agreement with generator labels: 337/338 = 0.9970
- Monthly amounts: P1 (single, 20s) 190,874 yen; P2 (family with
  children) 292,515 yen; P3 (couple, 60s) 141,271 yen
- Tests: 16 passed

Honest labelling: the purchase records are synthetic; the gold labels
are generator pre-labels, not human-confirmed (see data/LABELING.md).
The public statistics skeleton uses published values from the Statistics
Bureau's Family Income and Expenditure Survey, 2024 annual averages,
with sources; the single-person category breakdown is an estimate and
is marked as one.

## 2026-12-06: Rule fix, e-book store channel

The first gold evaluation found e-book purchases classified B0: no axis
B rule matched the store name. Added the keyword "ブラウザ" to the B2
rule. Gold axis B accuracy: 0.9333 -> 1.000.

## 2026-12-06: Rule fix, station counter channel

The full-dataset agreement check found commuter passes bought at a
station counter classified B0. Added the keyword "駅窓口" to the B1
rule. Agreement: 334/338 -> 337/338. The remaining disagreement (a gift
card) is deliberately left unclassified: the taxonomy has no category
for prepaid instruments, and the classifier must not guess.
