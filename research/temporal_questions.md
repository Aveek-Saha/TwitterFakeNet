# What does a temporal GNN learn about a sharing audience?

**Lead question.** When the first five accounts share a new story, how much of a temporal GNN's estimate of the story's verdict depends on messages from *other people's prior activity*? Does that dependence help on unseen stories?

A temporal graph can be analyzed without a neural network. What is specific to a trained GNN is the role of its learned messages, memory and update rules. Separate two findings throughout this study. A model may change its answer when we block a message, yet become more accurate when retrained without that channel. The first measures reliance. The second measures usefulness.

## A concrete path

Suppose Alice shared an older story A, then shared story B. Ben shared B later and subsequently appears among the first five observed sharers of story C. The possible path into Ben's representation is

```text
A ── 09:00 ──▶ Alice ── 10:00 ──▶ B ── 10:30 ──▶ Ben
                                                        │
                                         early audience of C
```

Arrows indicate how a model can pass information during chronological updates. One hop tells us Ben shared B. Two make Alice's earlier presence on B available to Ben. Three allow her earlier activity on A to reach him. If Ben shared B first, the same static edges exist, but the forward message from Alice through B is unavailable to Ben at that event. No inference of exposure, persuasion, endorsement or direct person-to-person transmission follows from this path.

## Four model questions

| Research question | Controlled intervention | Evidence to report |
|---|---|---|
| **How many hops carry useful information?** | Keep Ben's own event sequence fixed. Compare one, two and three strictly ordered hops using the same encoder width and query head. In the trained model mask messages from other users, then retrain without them. | Paired change in predicted probability, held-out log loss and average precision on the same stories. Report path availability and gains by prior activity. |
| **Does the order of previous encounters matter?** | Compare the time-respecting encoder with a static encoder on the same pre-cutoff edges. In a second control, exchange earlier sharers' time slots within a historical article and replay the affected histories. Keep the query audience fixed. | Does the ordered model outperform both controls? Stratify by whether a pair reappears in the same or opposite order. Include timing and overlap summaries as controls. |
| **What does learned memory retain?** | At the same query, rebuild states with 1, 7, 30, 90 days and all prior history. Reset both user and article states at each window boundary. Compare learned decay with fixed recency weighting and an equal-event-count control. | Plot loss against history length by user activity. Measure whether older paths add value after controlling for event volume. A window test alone cannot establish a universal memory half-life. |
| **Does the GNN learn reusable audience structure or remember specific accounts?** | Remove persistent ID embeddings, initialize new users identically, and compare with a model allowed to learn IDs. Test held-out publishers and separately evaluate users unseen during training who acquire history before a query. | Report coverage and within-source performance, separating users with short histories from users with none. Never use a future profile snapshot to initialize a historical state. |

### A second task with a graph outcome

**Can the model anticipate whether a story will reach a different audience, and does that behavior vary by verdict?** At the fifth share, predict which event comes next within 24 hours.

1. No sixth distinct account is observed.
2. The sixth account has no observed pre-story history.
3. It has history and previously shared at least one article with an early sharer.
4. It has history but no observed overlap with the first five.

Use a separate categorical head over the audience and candidate story. Never supply the sixth user as input. Keep the historical overlap graph frozen at the first observed share. Group simultaneous events, exclude ambiguous fifth/sixth boundaries and account for right-censoring near collection limits. An unseen account and a known account outside the immediate neighborhood are different outcomes. Assess multiclass log loss, class-specific calibration and performance conditional on the story verdict. The verdict is for evaluation only. Compare against simple popularity, time-gap and overlap predictors. This tests audience expansion in the recorded sample. Actual exposure and the identity of the person who caused a share remain unobserved.

## First experiment

1. Start with an explicit depth-limited temporal message-passing encoder. At a user query time, sample earlier story interactions. At each story recurse using the incoming edge's timestamp as the next strict cutoff. Use one common pooling head for the first five users. Train on the article verdict. Keep the graph-only analysis separate from the headline-enhanced variant.
2. Freeze histories immediately before the first observed share of each candidate. Let the head observe only the prefix available at scoring time. Use the same timestamps, activity counts and candidate features across variants. Exclude verdicts from node features. A recurrent memory model comes later because memory may already contain long paths even in a single layer.
3. First fit one-hop and two-hop models plus an independent sequence encoder and a simple pairwise-overlap baseline. On held-out examples, block the other-user channel and replay from clean states. For the reversed-order control, never move events across the cutoff. Restrict changes to matched time bins and report how many paths changed. Prefer equal-budget retraining and multiple seeds. Attention weights alone cannot establish reliance.
4. Use chronological story-family splits, an earlier validation interval and no shared near-duplicate claims across folds. Keep test histories chronological, with no test verdict updates. Report paired uncertainty by story family, per-source prevalence, and publisher-held-out results. Check sensitivity to prolific accounts and archive coverage. Work with the same eligible stories in each paired test.
5. A positive result needs gains over individual histories and overlap features that weaken when the relevant paths are disrupted. If masking changes scores but retraining performs equally well, report model dependence without a demonstrated predictive advantage. If chronological order adds little, a static history graph may suffice.

## Unadjusted overlap by source

**Update.** The [stratified analysis](README.md#a-pilot-result-that-changes-the-question) finds much smaller gaps after weighting by the number of returning users. Read the following counts as the starting observation.

I counted an overlap when any pair among the first five distinct sharers previously shared the same earlier article ID. Both historical events must precede the first observed share of the candidate. The two historical shares need no particular order for this statistic.

| Dataset | Fake-labeled among stories with prior overlap | Fake-labeled among stories without prior overlap |
|---|---:|---:|
| GossipCop | 2,236 / 16,079 (13.9%) | 815 / 1,085 (75.1%) |
| PolitiFact | 152 / 192 (79.2%) | 185 / 451 (41.0%) |

The association reverses between sources. This is an exploratory observation from the full archive. It could reflect differences in time coverage, publishers, article matching, collection or user activity. It does not establish a behavioral mechanism. In particular, a user has fewer opportunities to overlap early in the collection.

**Further checks after stratifying by returning count.** Does the reversal persist when the two groups are matched within each source on observation month, publisher where feasible, number of returning sharers, their prior activity, time to five and the popularity of prior stories? Report how many matched examples survive and whether covariates actually balance. Restrict to cases with adequate prior observation time. Repeat after excluding the highest-volume accounts and cases with timestamp ties. Compare a common encoder with separate source-specific readouts as a diagnostic, and test a source-blind model on the other domain. Measure whether restricting messages to previously shared stories helps or hurts in each domain. If either domain lacks comparable cases, say so. Full-archive summaries have already been inspected, so any holdout evaluation here is exploratory.

## Path coverage and limits

- 16,277 of 17,807 eligible stories have at least three early sharers with a strictly ordered three-hop history. Availability is high. Whether those paths add information remains open.
- 16,271 have a pair with prior overlap. In 15,874, some pair shared at least two earlier stories in a consistent order. A story can include pairs showing both orderings. High prevalence makes a binary order indicator a weak way to isolate the effect of timing. Compare order changes and time gaps instead.
- 1,268 prefixes contain a tie within the first five or across the fifth and sixth accounts. The screen breaks ties by ID. Same-second events cannot pass messages to each other.
- Of 17,047 stories with a strictly later sixth account, 15,305 have a sixth user with prior history and 14,820 have a sixth user linked to the early audience. Only 485 returning sixth users have no prior overlap. Treat expansion as secondary. These are unbounded counts before applying a 24-hour window or censoring rules.

[Counts by source and verdict](temporal_support.csv) come from the [path screen](temporal_support.py). The prefixes `one_`, `three_` and `all_` mean at least one, at least three and all five early users respectively. Depth is the minimum available path length, not a measured neural effect. These counts use the same original-tweet union as the [feasibility screen](README.md), before grouping related article IDs.

```bash
python3 -m unittest discover -s research
python3 research/temporal_support.py --archives /mnt/c/Users/aveek/Downloads --zip /tmp/fakenet-tools/usr/lib/7zip/7z
```
