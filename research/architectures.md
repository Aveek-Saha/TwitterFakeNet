# Does the history of the first five accounts predict who joins next?

[Interactive comparison](https://home.aveek.io/TwitterFakeNet/#pilot) · [Source code](architectures.py) · [Original pilot](pilot.md) · [GPU setup](README.md#cuda-training-in-wsl)

**The most useful model forecasts changes in audience composition.** On 5,868 later GossipCop stories, combining historical pair features with a three-state forecast reduced 24-hour log loss from 0.3228 to 0.3187. Pooling the same pair information gave 0.3186. The assignment of relationships to particular accounts contributed little. We found no consistent gain on the separate task of predicting a fake label.

These are two proposed adaptations for this dataset. Priority in the literature and performance on independent data remain open.

## Proposal 1. Attention over prior co-sharing by the early accounts

The [pilot](pilot.md) encodes each early account's recent sharing neighborhood separately. Consider a case where the five accounts share many of the same earlier stories. They might repeatedly share within minutes of each other, or they might share weeks apart. The old overlap totals cannot tell these cases apart.

[DyGFormer](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d611019afba70d547bd595e8a4158f55-Abstract.html) encodes common neighbors across two event histories. Here, the new article has no pre-query history. We instead compare all ten pairs of its early accounts, in both directions. [TGAT](https://arxiv.org/abs/2002.07962) motivates attention over timestamped neighborhoods. [DECOR](https://bhooi.github.io/papers/decor_kdd23.pdf) motivates adjusting for node degrees. We use fixed overlap normalization and inverse popularity alongside learned attention. The code does not reproduce DECOR’s block model or the full sequence model of DyGFormer.

1. Freeze the user–article graph just before the first share. For each account, combine its activity and recency with the pilot’s two-hop representation over time-respecting paths through earlier articles.
2. Construct a directed graph on the first five accounts. For each ordered pair, encode whether both have history, the log number of common articles, cosine similarity of binary histories and mean inverse square root of audience size over shared articles. Popularity is measured at the freeze.
3. Add the fraction of co-shares completed in the past 30 days, time since the last co-share, fraction shared within an hour of one another and mean signed order. A positive order means the first account usually shared earlier. Ties contribute zero. All accounts with no co-shares have zero overlap values. The history flag distinguishes unknown pairs.
4. Map each pair of account representations and its relation features into a message. For each receiving account, use softmax attention over the four other accounts. Average the resulting messages across the five accounts. Concatenate with the original personal and graph summaries and the learned history representation for prediction.

The full-history pair features add observations beyond the pilot’s six recent stories per account. The comparison against the pilot measures that entire change. The pooled and shuffled controls isolate the value of attaching those observations to specific accounts.

## Proposal 2. Predict a trajectory of audience states

The original pilot predicted one outcome per story. The [two-clock analysis](pilot.md#audience-expansion-depends-on-how-we-count-arrivals) suggests separating whether anyone returns from whether the audience crosses a historical boundary. [SEAGEN](https://people.eng.unimelb.edu.au/jianzhongq/papers/PAKDD2023_FakeNewsDetection.pdf) studies evolving propagation and event timing. We adapt [discrete-time neural Markov models](https://link.springer.com/article/10.1186/s12874-026-02769-5) to the cumulative audience observed after the fifth account.

| State | Meaning since prediction time | Allowed next states |
|---|---|---|
| 0 | No returning account has joined | 0, 1, 2 |
| 1 | Returning accounts have joined, all linked to at least one of the five | 1, 2 |
| 2 | At least one returning account has no prior story in common with any of the five | 2 |

A returning account must have a history before the story began. Newcomers can arrive in any state. Outside means no observed shared article. It does not establish a distinct social community.

At the fifth share the network predicts three transition matrices, one per interval ending at 1, 6 and 24 hours. Each has a three-way softmax for transitions out of state 0. A sigmoid estimates the chance of moving from state 1 to 2 in the last two intervals. State 2 is absorbing. This uses 11 logits. Starting at state 0, multiply the probability vector by successive matrices to get the three forecasts. The probability of ever reaching an outside account cannot decrease.

Training minimizes the negative log probability of the observed path. Later states are supervision only. Inference uses the same five accounts at all horizons, without any later observations. The separate-horizons control uses the same encoder and three three-way softmax outputs with the same state labels. It imposes no transition constraints. The temporal and tabular controls use the same two output designs with the earlier encoders.

## Results on the rolling test quarters

Both tasks use the [pilot time windows, eligibility rules and samples](pilot.md#training-protocol). Test queries fall in January–June 2018. Each comparison uses the same stories within a row. Lower log loss is better. AP is average precision. Intervals are paired 95% calendar-week bootstrap intervals for the difference in log loss, using 4,000 resamples.

### Predicting outside arrival by 24 hours

| Sample | Stories | Temporal GNN | Pair GNN, direct | Pair GNN, separate horizons | Pair GNN, transitions | Transition minus temporal [interval] |
|---|---:|---:|---:|---:|---:|---:|
| Deduplicated | 5,868 | 0.3228 | 0.3222 | 0.3213 | **0.3187** | −0.00414 [−0.00541, −0.00287] |
| Headline overlap required | 3,714 | 0.3536 | 0.3557 | 0.3561 | **0.3498** | −0.00383 [−0.00693, −0.00077] |
| Ten busiest accounts removed | 5,693 | 0.3716 | 0.3733 | 0.3713 | **0.3682** | −0.00335 [−0.00632, −0.00064] |

On the main sample the transition model improved AP from 0.5329 to 0.5446, Brier score from 0.0927 to 0.0914 and ten-bin calibration error from 0.0144 to 0.0088. Its loss was lower in both quarters. The matched separate-horizons comparison isolates the forecasting method better because the direct model sees only one binary target. At 24 hours the paired difference against separate horizons was −0.00260 [−0.00425, −0.00102].

| Main sample | Stories reaching outside | Separate horizons | Transitions | Difference [interval] |
|---|---:|---:|---:|---:|
| 1 hour | 261 | 0.1193 | 0.1195 | +0.00023 [−0.00085, +0.00130] |
| 6 hours | 566 | 0.2327 | 0.2331 | +0.00045 [−0.00147, +0.00237] |
| 24 hours | 847 | 0.3213 | 0.3187 | −0.00260 [−0.00425, −0.00102] |

The gain was concentrated at the horizon used for checkpoint selection. The evidence for earlier gains is inconclusive.

### Which part helped?

Each row below uses the same transition objective on the main sample. Every altered model was retrained.

| Inputs and encoder | Log loss | AP |
|---|---:|---:|
| Tabular neural model on the original summaries | 0.3313 | 0.5196 |
| Original temporal encoder | 0.3239 | 0.5307 |
| Pair network with the eight relation features zeroed | 0.3207 | 0.5381 |
| Edge features pooled without account identities | 0.3186 | 0.5445 |
| Pair graph randomly reassigned to account positions | 0.3187 | 0.5444 |
| Pair graph with observed endpoints | 0.3187 | 0.5446 |

With the same architecture, removing the pair features increased loss by 0.00202 [0.00128, 0.00279]. Shuffling preserved the internal pair graph and reassigned its nodes within each story. Pooling replaced endpoint embeddings with the group mean and used one attention distribution over all directed edges. The loss difference between the full and pooled versions was +0.00002 [−0.00002, +0.00006]. The simpler pooled version is a strong candidate for replication.

Adding transitions to the original temporal encoder alone scored worse than giving it separate horizons (0.3239 vs 0.3210). The two proposals work best together in this pilot. This does not establish why. The pair encoder has extra capacity, and the controls do not isolate every optimization effect.

### Predicting a fake dataset label

| Sample | Stories | Temporal GNN | Pair GNN | Pair minus temporal [interval] |
|---|---:|---:|---:|---:|
| Deduplicated | 5,962 | 0.1118 | 0.1115 | −0.00035 [−0.00196, +0.00105] |
| Headline overlap required | 3,761 | 0.1479 | 0.1493 | +0.00142 [−0.00041, +0.00310] |
| Ten busiest accounts removed | 5,792 | 0.1366 | 0.1358 | −0.00089 [−0.00256, +0.00077] |

All three intervals contain zero. The verdict model never receives the expansion outcomes. These data provide little reason to replace the earlier verdict model.

## Scope and reproduction

The six sets of rolling predictions match the original pilot’s test timestamps and outcomes. We repeated the temporal baseline on CUDA so the new comparisons share the training device and minibatch order. Numerical differences from the earlier CPU pilot are expected. Each variant uses three seeds (41–43), AdamW, a batch size of 512 and the best validation checkpoint over 12 epochs. We average test probabilities. The 342 fits include all samples, quarters, seeds and controls. The controls on the transition model were added after inspecting initial results.

These are exploratory comparisons on previously inspected GossipCop periods. The screens share stories. The weekly intervals condition on trained models and omit uncertainty from training, model selection, cross-week dependencies and multiple comparisons. The matched historical cutoff, headline relevance, incomplete observations and label availability caveats in the [original pilot](pilot.md#sampling-and-limitations) still apply. We have not verified transfer to PolitiFact or another archive.

With the [private pilot inputs](pilot.md#reproduce) and its stored reference predictions in place, run the following in WSL. Intermediate files go under the private sibling directory. Use a new output directory for a new run and pass it to the evaluation command with `--runs`. Pair features only need building once for each screen.

```sh
.venv/bin/python research/pairs.py
.venv/bin/python research/architectures.py
.venv/bin/python research/architectures.py --controls
.venv/bin/python research/architectures.py --checks
.venv/bin/python research/evaluate_architectures.py --publish
npm run build
```

The last Python command checks the reference observations, prints per-seed and per-quarter scores, and writes aggregate metrics to `web/experiments.js`. No account identifiers, row-level predictions or learned weights are published.
