# Research questions and earlier feasibility studies

**[Current study plan and audience expansion results](study.md)**

The active project focuses on predicting misinformation, testing how temporal GNNs help and forecasting audience expansion. The remaining tweet IDs are out of scope. The questions below document the broader options considered before selecting these aims.

**Data update, 12 December 2026.** The [recovery audit](recovery.md) increases original tweet ID coverage to 99.94%. The expanded graph contains 18,358 stories reaching five users. The [new overlap results](recovered_overlap.csv) change the sign of the PolitiFact comparison stratified by returning users. The figures below describe the earlier two-scrape baseline and are retained for comparison.

**Earlier proposal.** Given the first five distinct accounts observed sharing a story, does passing messages through *earlier stories and their audiences* improve prediction of the new story’s FakeNewsNet verdict after accounting for how much history was observable?

[Review of 49 works](literature.md) · [Path examples and interventions](temporal_questions.md) · [Overlap results](overlap_audit.csv) · [Archive counts](feasibility.txt)

The original study reduced an account’s full history to one label. Here the same person can appear with different outcomes. Question 2 preserves the original user-centered aim. Question 1 gives us substantially more distinct test outcomes. Questions 7–11 ask what the trained GNN itself uses. No model has been fitted in this study yet.

## A pilot result that changes the question

Two early accounts **overlap** if both previously shared the same article ID. A **returning account** has at least one earlier article. Freeze history just before the story’s first observed tweet. The table shows the percentage of fake-labeled stories with overlap minus the percentage without overlap, in percentage points. Each source is analyzed separately.

| Comparison | GossipCop gap | Stories with both groups represented | PolitiFact gap | Stories with both groups represented |
|---|---:|---:|---:|---:|
| All stories reaching five accounts | −61.21 | 17,164 | +38.15 | 643 |
| Require at least two returning accounts | −59.71 | 16,386 | +13.54 | 320 |
| Compare within exact returning count | −8.94 | 16,386 | +2.13 | 320 |
| Also match observation month | −7.45 | 7,780 | +5.20 | 153 |
| Also match prior activity band | −4.24 | 249 | +8.33 | 42 |
| Also match URL host | −16.67 | 14 | Undefined | 0 |

The [raw counts](temporal_questions.md#unadjusted-overlap-by-source) look like a reversal. Yet 778 of 1,085 GossipCop and 323 of 451 PolitiFact stories without overlap have fewer than two returning users. Overlap is impossible for them. Even among those with two or more, five returning people offer ten possible pairs while two offer only one.

**How the comparison works.** Keep strata containing both overlap and no-overlap stories. Average each group’s fake-label percentage across those strata using identical weights equal to the smaller group count in each stratum. With returning count alone, the weighted rates are 64.24% versus 73.17% for GossipCop and 71.00% versus 68.87% for PolitiFact. Gaps use unrounded rates. Weight totals are only 270 and 78 respectively. The table counts all stories in retained strata. It does not count matched pairs. Activity is the sum of the five users’ distinct previous article counts, grouped as 0, 1, 2–3, 4–7 and so on. Month is UTC. Host is a proxy for publisher.

**Interpretation.** Both the population and its weighting change across rows. Sparse comparisons can be unstable. The smaller gaps show sensitivity to observed history. They cannot identify how much of the raw gap is caused by missing history, establish a cross-domain reversal, or show whether a GNN will help. The last row illustrates lack of comparable cases. The [full table](overlap_audit.csv) includes variants excluding ties. These are exploratory results from the full archive before grouping related stories.

## Twelve research questions

| ID | Question | Decisive comparison or measurement |
|---|---|---|
| 1 | Can an early audience predict an unseen story’s verdict? | On the same five accounts, compare individual histories, pairwise summaries and messages from other users via earlier articles. |
| 2 | Whose next observed new story will carry a fake label? | At each quarter boundary, condition on a returning user sharing a newly observed story next quarter. Predict the first such outcome using pre-quarter history. Compare one or two prior articles with longer histories. Count distinct outcome stories. |
| 3 | How early is the graph useful? | Score at 1, 3, 5 and 10 accounts on a common cohort, then report coverage separately. Also score all eligible stories at 1, 6 and 24 hours after first observation, including slow stories. |
| 4 | Does structure add information beyond topic, publisher and observation opportunity? | Match model inputs, measure within-source gains, hold out publishers and perturb degree-preserving historical edges. Probe embeddings for source and activity. |
| 5 | Which relations help? | Compare sharing, timestamped retweets and publisher edges separately and jointly. Compare directed following with co-sharing only in a retrospective study of the same users. |
| 6 | Do learned patterns transfer to new audiences? | Test unseen accounts with and without new history, unseen publishers and both directions of GossipCop–PolitiFact transfer. Compare ID-free and ID-aware models. Report limited support. |
| 7 | How far do useful messages travel? | Compare one, two and three strictly time-ordered hops with matched capacity. Distinguish the other sharer’s presence from their own earlier history. |
| 8 | Does encounter order matter when connections are identical? | Compare static and temporal encoders. Swap historical event order within articles, replay, and compare with a timing-only model. |
| 9 | How long is useful graph memory? | Rebuild states using 1, 7, 30, 90 days or all history. Compare equal event budgets, fixed decay and learned memory. |
| 10 | Which messages change a prediction, and should the model sometimes ignore them? | Block messages, replay from clean states, compare matched random removals, then retrain. Test a rule for using neighbors only when reliable. |
| 11 | Can self-supervision recover reusable communities? | Mask past interactions or forecast the next observed topic using training history only. Test frozen embeddings under few labels and source shift against random initialization, activity and simple community assignments. |
| 12 | Will a story reach new parts of the network or reinforce its early audience? | Predict the [sixth account category](temporal_questions.md#a-second-task-with-a-graph-outcome) or subsequent audience composition within 24 hours. Separate unknown users, previously connected users and known outsiders. |

## Three studies worth pursuing

### 1. Does cross-article message passing survive a fair comparison?

Start with questions 1, 4, 7 and 8. [DECOR](https://bhooi.github.io/papers/decor_kdd23.pdf) already tackles degree effects and [SEAGEN](https://jianzhongqi.github.io/assets/pdf/PAKDD2023_FakeNewsDetection.pdf) already models event timing. [Karn and Jensen’s preprint](https://arxiv.org/abs/2512.06638) questions the value of edges in shallow article graphs. The open test here is whether the earlier activities of people outside the five-person audience help after controlling for both personal history and opportunities to overlap.

1. **Validate the observations.** FakeNewsNet used [headline-derived searches](https://arxiv.org/pdf/1809.01286). Audit a sample stratified by source, verdict, year and overlap. Record direct URL matches, discussion of the same claim, corrections, unrelated matches and ambiguous timestamps. Check disagreements between the earliest tweets and reliable publication dates. Rerun on a stricter subset. Establish the source of each headline and remove explicit verdict text.
2. **Construct the graph.** One edge per account and article at the first observed matching tweet. Group canonical URLs, near-duplicate headlines and repeated claims before splitting. Exclude ambiguous tweet matches and conflicting IDs. Remove the query family from its history. Freeze all historical features just before first observation. The head sees the prefix up to scoring time. Process equal timestamps together without passing simultaneous messages. Report sensitivity to tied boundaries.
3. **Build strong controls.** Compare headline and URL host plus time and prefix timing, then add activity, per-user topic sequences and time-decayed pooling. Add degree, pairwise overlap and historical article popularity. Include both boosted trees and an independent neural encoder with the same pooling head. Keep a graph-only comparison and a headline-enhanced one. Use train-only transformations.
4. **Estimate unexpected overlap.** Count shared earlier stories across all ten early pairs. Compare with the mean under repeated historical edge swaps within time and topic bins that preserve account activity and story popularity. Avoid duplicate edges, future events and events preceding the story’s availability. Record successful swaps and dispersion. Report excess counts and flag zero-variance cases. This continuous comparison retains information lost by the binary overlap indicator. It remains to be run.
5. **Test messages.** Use a depth-limited [TGAT](https://arxiv.org/abs/2002.07962) variant before recurrent memory. Score identical queries at each depth and after disabling peer messages. For an order control, permute timestamps within historical articles in narrow bins, retain the same edges, and measure changes in user recency. Compare with separately retrained models on perturbed histories. Keep the original personal-history branch fixed in the peer intervention. See the [ordered path example](temporal_questions.md#a-concrete-path).
6. **Make the decision.** The primary comparison is paired held-out log loss against the strongest validation-selected individual-history plus overlap control. Improvement across windows that weakens after degree-preserving swaps supports useful structure. If the temporal model also beats the static control and loses its advantage under time perturbation, order deserves further study. If only masking hurts, the fitted model relied on messages, but another model can compensate. A null result can explain when simple overlap suffices.

### 2. When should the model ignore its neighbors?

Questions 9–11 suggest a methods paper if benefits vary by coverage. Compare the two raw tweet archives on the same queries, holding audience and scoring time fixed while changing the historical edges available. Separately rebuild prefixes from each scrape to measure selection effects. These are overlapping snapshots of the same collection. Simulate random loss, loss of active accounts and shortening the observation window. Keep truth labels fixed.

Following the idea of [SSPC](https://aclanthology.org/2026.emnlp-main.1279/), train a small model on rolling out-of-fold predictions to combine personal-history and peer-message estimates using observable history length, active pair counts and unexpected overlap. Compare always using peers, never using peers, a constant blend and a simple minimum-history rule. Test on later periods and unseen publishers. Report calibration, log loss and how often peers are used at each coverage level. If a constant blend wins, the adaptive rule has no demonstrated advantage.

### 3. Can we forecast audience expansion without using verdicts?

Question 12 offers a second primary outcome if graph histories predict spread better than veracity. Only 485 of 15,305 returning sixth accounts lack overlap with the early audience in the unrestricted screen. Start by sizing the full 24-hour distribution. Predict both whether more accounts arrive and the fraction of subsequent distinct arrivals from outside the historical neighborhood, conditional on arrivals. Keep first-time accounts separate. Treat incomplete follow-up as censored. Compare with burst timing, prior audience diversity and simple community counts. Use verdicts only to break down performance afterward.

Question 2 is the closest continuation of the original project. Defer it until there are enough independent outcome stories per window. Aggregate across users and account for clustering by both user and story. Avoid treating absence of a recorded share as a negative example.

## Evaluation boundaries

- Use rolling chronological training, validation and test windows by first observation of each story family. Require scoring times to fall inside the assigned period. Exclude unfinished outcomes at split boundaries. Freeze tuning before evaluating later windows. The archive has already been explored, so an external replication would strengthen any claim.
- Omit source folders, future activity, final popularity and historical verdicts from features. Verdict availability dates are unknown. Training on archived labels is retrospective. Exclude the April 2022 profiles and follow graph in the Tweego archive from 2007–2018 forecasts. Treat unevenly captured retweets as a separate sensitivity test.
- Start within GossipCop. Report PolitiFact separately, with uncertainty. Track average precision against prevalence, Brier score and calibration alongside log loss. Pair predictions by story, aggregate by claim family and check uncertainty across calendar blocks and training seeds. Repeat without the busiest users or largest publishers. Distinguish transfer without target tuning from adaptation.
- Co-sharing records neither exposure nor endorsement. Counterfactual changes to model inputs explain model behavior. They cannot establish who influenced whom. All targets describe this observed collection.

## Feasibility from the two original scrapes

[Fresh counts](feasibility.txt) use the union of original tweets in both archives, independent of the earlier filter for popular accounts. After removing multiply linked tweet IDs and conflicting article IDs, the sample contains **450,791 users, 21,016 article IDs and 1,224,544 unique user–article pairs**. These are screening counts before URL or claim grouping. They do not demonstrate GNN performance.

| Check | Count | Implication |
|---|---:|---|
| Stories reaching five distinct accounts | 17,807 | A workable article-level task |
| Of those, at least three of the first five had earlier graph activity | 16,297 | Most early audiences offer some neighborhood information |
| Stories reaching five within 24 hours of first observation | 16,144 | A fixed time horizon is also feasible |
| Users with two or more distinct stories | 75,211 | Most accounts cannot supply a next-share outcome |
| Users with at least five stories | 15,507 | Restricting users to long histories changes the population |

Among the 17,807 stories reaching five accounts, only **3,388** carry a fake label. The five-share requirement retains 3,388 of 5,047 fake-labeled stories and 14,419 of 15,969 real-labeled stories. An always-real classifier would score about 81% accuracy on this subset. The fixed time evaluation should include low-volume stories and report coverage by class.

Of the 7,491 qualifying stories first observed in 2018, only 114 come from PolitiFact. Make GossipCop the primary within-source test and show uncertainty for the smaller PolitiFact check. The quarterly next-share screen gives 9,058 users across 1,278 stories in Q1 2018, versus 1,702 users across just 17 in Q4. Avoid treating thousands of observations of a few outcomes as independent evidence.

### Reproduce the counts

From the repository root with the four CSVs in the sibling FakeNewsNet checkout, run the following command. Supply the 7-Zip executable path through `--zip` if needed.

```bash
python3 research/feasibility.py --archives /mnt/c/Users/aveek/Downloads --zip /tmp/fakenet-tools/usr/lib/7zip/7z
```

The [screening script](feasibility.py) reads archive data in memory and prints aggregates. It uses tweet creation timestamps, breaks ties by ID and measures prior history strictly before the candidate's first observation. Quarterly counts require a prior share and a story first seen anywhere in the cohort during that quarter. This research directory is independent of the legacy training and audit code.

To reproduce the overlap table and run the synthetic chronology and weighting tests, use the same CSV and archive locations.

```bash
python3 research/overlap_audit.py --archives /mnt/c/Users/aveek/Downloads --zip /tmp/fakenet-tools/usr/lib/7zip/7z
python3 -m unittest discover -s research -v
```
