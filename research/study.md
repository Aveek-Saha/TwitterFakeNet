# Predicting misinformation and audience expansion with temporal graphs

**Central question.** Given the first five accounts observed sharing a story, what does their history of sharing *with other people* tell us about the article’s verdict and the audience it will reach next?

Use the [recovered graph](recovery.md) as the working dataset. Leave the remaining tweet IDs unresolved. The project has two prediction targets and one shared investigation of temporal GNNs. Start with independently trained models for each target. This lets us discover whether the same representation helps both. The counts below are exploratory. The [first trained models](pilot.md) cover the fifth-share verdict and 24-hour expansion tasks.

The [second experiment](architectures.md) tests attention between pairs of early sharers and a three-state audience forecast. The [third experiment](history.md) compares recurrent and hypergraph models with pooled histories and adds July 2018 as a later test period. The [fourth experiment](networks.md) examines monthly co-sharing walks and recent communities. A separate retrospective analysis measures later follow ties among early sharers and returning arrivals.

## 1. Misinformation prediction

**Can the early audience improve article-level predictions on later, unseen stories?** Estimate the probability of a fake label in FakeNewsNet. One user may appear on stories with either verdict. Keep the first observed matching tweet as the clock origin. The fifth distinct account defines prediction time. Group same-second events, excluding ambiguous fifth/sixth boundaries in the main analysis.

Start with all stories reaching the cutoff, including audiences with little history. Report separately on the subset eligible for expansion. Compare at 1, 3, 5 and 10 accounts on common stories, then at fixed times to include slow stories. Show coverage by label. Compare a graph-only model with a headline-enhanced variant. Use log loss, average precision against prevalence and calibration. Check whether the network helps on unseen publishers.

## 2. How temporal GNNs help

Use the same user–article event stream for both tasks. Freeze history immediately before the candidate’s first share. Only the early query accounts and their recorded arrival times become available between that instant and the fifth share. A later account's identity, eventual popularity and future interactions stay hidden.

| Comparison | What it isolates |
|---|---|
| Headline, domain, calendar and prefix timing, then pooled personal histories | Contribution of who arrived and what each account shared earlier |
| Add earlier article popularity, prior activity, pairwise overlap and the size of the combined historical audience | How far simple graph statistics can go |
| Static message passing versus time-respecting one-, two- and three-hop neighborhoods | Whether chronology and more distant accounts help |
| Keep edges fixed, perturb earlier event order within articles and replay | Dependence on temporal order, checking that changed recency alone cannot explain the result |
| Block other-user messages at inference, then retrain without them | What a fitted model uses and whether that information improves held-out predictions |
| Compare short histories with full history under equal event budgets | Whether longer memory helps either task |

Begin with a depth-limited temporal attention model, then compare a recurrent Temporal Graph Network if earlier histories add information. See the [path example](README.md#time-respecting-paths) and [method review](literature.md). Use the same information, tuning budget and evaluation stories across paired variants. Measure the change in held-out loss separately for each outcome. If temporal messages help expansion alone, that is a substantive result about what the network encodes.

## 3. Computational social science of audience expansion

**How quickly does a story reach beyond its early audience, and how far does it travel over time?** Use one observation per story and one first arrival per account. Later accounts fall into three mutually exclusive categories based on the frozen history.

- A **linked account** previously shared at least one article with an early account.
- An **outside account** previously shared an article in the archive but had no earlier article in common with any early account.
- A **newcomer** has no recorded history before this story. Its relationship to the audience is unknown.

A lack of prior co-sharing is a measurable local boundary. A claim about crossing communities requires a separate test. For that test, fit communities on the historical bipartite graph at each rolling cutoff, freeze assignments, and measure the share of arrivals from communities absent among the early five. Keep unassigned accounts separate. Check robustness to community resolution and to a graph rewired while preserving user activity and article popularity. Avoid claims about endorsement, exposure, persuasion or ideological polarization.

### Two clocks for expansion

1. **Elapsed time.** At the fifth account, forecast the probability of at least one outside arrival within 1, 6 and 24 hours. Model the chance of further activity and the composition of that activity separately. An inactive story and a story that continues within its existing audience have different outcomes.
2. **Number of arrivals.** Forecast whether an outside account appears among the next five returning accounts within 24 hours. For an unconditional prediction, include a separate outcome for fewer than five returning arrivals. The fixed-count comparison below is conditional on reaching five. Never use that future count as a model input.

Score forecasts using log loss, calibration and class-specific precision–recall. Compare against elapsed time, activity, overlap and community diversity. Withhold verdicts when predicting expansion. Use verdicts only for stratified analysis. Future expansion must never enter the article prediction features.

## Pilot on the recovered graph

The [screen](audience.py) uses original tweets only and pools both sources for feasibility. Among 18,358 stories reaching five accounts, exclude 393 ties across the fifth and sixth accounts, one cutoff too close to the source’s last recorded event, and 1,124 stories with fewer than two returning early accounts. This last restriction ensures observable historical links are possible for several early accounts. Recheck with other thresholds. There are 16,840 eligible stories, 16,519 from GossipCop and 321 from PolitiFact.

| After the fifth share | No more accounts | Only newcomers | Returning accounts all linked¹ | At least one outside account | Outside share of eligible stories |
|---|---:|---:|---:|---:|---:|
| 1 hour | 1,811 | 175 | 13,716 | 1,138 | 6.8% |
| 6 hours | 1,003 | 165 | 13,410 | 2,262 | 13.4% |
| 24 hours | 663 | 152 | 12,813 | 3,212 | 19.1% |

¹ These stories may also have newcomers. Each row partitions the same stories. A common 24-hour cutoff against the last observed event per source limits end-of-archive censoring. Individual story capture can still end earlier. The [explorer](https://aveek-saha.github.io/TwitterFakeNet/#audience) distinguishes the two sources.

### What changes when we hold the number of arrivals fixed?

In GossipCop, the unadjusted 24-hour rates are 35.46% for fake-labeled stories and 14.31% for real-labeled stories. The direction changes after accounting for historical coverage. The following comparisons use **the same 4,296 stories and identical weights** in both rows. Each story had at least five subsequent returning accounts in 24 hours, with no tie across the fifth and sixth such arrivals.

| At least one outside account appears… | Fake-labeled | Real-labeled |
|---|---:|---:|
| Among the next five returning accounts | 31.81% | 21.00% |
| Among all returning accounts in 24 hours | 58.65% | 69.18% |

Compare within first-observation month, number of returning early users and total personal activity of those five accounts, binned as 0, 1, 2–3, 4–7 and so on. Average each label's within-cell percentages using the smaller label count as the common weight. Only 202 strata contain both labels. Their weights sum to 463. Substituting the number of distinct earlier articles for summed activity gives the same ordering. See the [comparison script](compare.py). The targets `outside_if_five` and `outside_in_five` correspond to the second and first rows respectively.

**Hypothesis to test.** The first few returning sharers may mix across prior audiences differently from the larger audience accumulated over a day. More arrivals give more opportunities to observe an outside account. Plot first outside arrival both by rank and by elapsed time, alongside the distribution of total arrivals. Estimate a discrete-time probability of first outside arrival conditional on the preceding arrivals. Check the effects of topic, publisher, high-activity accounts and the number of early users with prior history. Selection on future growth and sparse comparison groups can change the result. The PolitiFact equivalent has only 15 comparable stories. Treat the contrast as exploratory and source-specific.

## Evaluation and reproduction

Validate tweet–article relevance, group repeated claims and canonical URLs, then recompute the screen. Use rolling chronological splits with training outcomes fully observed before validation and test queries. Fit text transforms, communities and learned features on eligible history alone. Keep verdicts out of graph updates. Allow subsequent observed interactions to enter history in timestamp order. Exclude the 2022 follow and profile snapshot from historical forecasts. Report any use of the later network as retrospective. Check uncertainty by claim family and calendar block across seeds. The archive has already been inspected, so these analyses remain exploratory.

Follow the [build instructions](README.md) for the private Parquet files and aggregate comparisons.
