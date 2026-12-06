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

## 2026-12-06: Classifier rule fixes from the v2 gold evaluation

The first v2 gold evaluation found 3 disagreements in 34 examples. Per
the project discipline, all three were fixed on the rule/data side and
the gold was not touched: item matching now prefers the item text over
the store text (a classroom in a store name no longer steals a tuition
purchase); annual-payment keywords and insurance were added to the
contract detection; and the car-insurance item gained its missing
annual purchase forms. After the fixes: item accuracy 1.000, leaf
accuracy 1.000 (34/34).

## 2026-12-06: Version 2.0, Explorer method at 10x precision

Rebuilt on the design method of Jeff's Content Taxonomy Explorer, at
the raised target Jeff set the same day (10x the Explorer's precision
by default):

- Hierarchy: 2 / 13 / 35 / 314 items / **1,376 leaves** (item x purchase
  form; only combinations that exist). Explorer baseline: 136 leaves.
- Attributes: 39 groups, 136 labels, 53,664 of 53,664 cells filled
  (100%); 12,384 cells (23.1%) in the nine assumption-only groups are
  flagged provisional with reasons.
- Anchors: 70 published points (FIES 2024: 50 mid categories + 10 major
  for two-or-more-person households, 10 major for single households),
  retrieved from the official summary PDF with sources. Published
  rounding differences between mid sums and major values (-2..+1 yen)
  are recorded in data/anchors.json.
- Verification: **9,894/9,894**, all matched, by an independent
  recomputation (Explorer baseline: 680 checks). Tamper detection is
  covered by a test.
- Passive spend (level 1 S2, not operated by the person) allocates to
  61,296 yen/month, 20.4% of the total.
- Kept from v1: the rule classifier + gold discipline (now to leaves),
  workbook/docs/changes machinery, zero use minutes for infrastructure
  services. Dropped: the synthetic dataset and generator, the persona
  aggregation, the 2-axis taxonomy and all v1 model outputs. The v1
  gift card, previously unclassified, now has an item.
- Not obtained, stated plainly: item-level FIES amounts (e-Stat annual
  report) and a time-use anchor (Survey on Time Use); anchors therefore
  stop at mid-category level and time is coefficient-only.
