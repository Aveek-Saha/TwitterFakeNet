# What did the early accounts share before this story?

[Interactive results](https://home.aveek.io/TwitterFakeNet/#pilot) · [Models](history_models.py) · [Earlier experiments](architectures.md)

**The strongest signal for the GossipCop verdict was the history of earlier audiences.** We tested five ways of representing past stories, including a hypergraph that connects several early accounts through the same article. The new forecasts improved on our earlier temporal GNN for verdict prediction across three samples and a later month. Even a simple model pooling the richer history was competitive. For audience expansion, the earlier pooled-pair transition model remains a strong baseline.

## What changed

Suppose three of the first five accounts previously shared the same article. A pair graph can represent three links between them. A hypergraph can represent the one event they had in common. Each account might have arrived at a different stage of that article's growth. We can observe how the earlier audience changed after each account joined, up to the instant before the new story first appeared.

[AllSet](https://arxiv.org/abs/2106.13264) motivates aggregation through shared hyperedges. [Temporal Graph Networks](https://arxiv.org/abs/2006.10637) and [JODIE](https://arxiv.org/abs/1908.01207) motivate recurrent updates on time-ordered interactions. Here memory is local to the forecast. We reconstruct it from up to 12 previous stories per early sharer. We make no priority claim for these adaptations.

### Inputs and safeguards

For each historical share, [construct](memory.py) 11 features without text, host, verdict or learned account identifiers.

- Time since that share, delay from the older article's first share, number of earlier sharers, gap since the preceding distinct second and account activity before that event.
- Historical article size at the freeze, growth after that account joined, its relative arrival position, the fraction of historical participants with no earlier activity, mean log prior activity and growth within the next day capped at the freeze.

For example, if a user shared a previous story only two hours before the new one appeared, only those two hours can contribute to its subsequent growth. Shares simultaneous with the new story's first post are excluded. Concurrent arrivals on the older article do not count as preceding or subsequent arrivals. We break ties in the bounded event sequence by article ID. The article IDs only group events and break ties.

The five candidates share the [pilot's](pilot.md) arrival, personal and graph summaries plus means and maxima of the [pair features](architectures.md), using absolute lead for direction strength. Each event message also carries the account's activity and recency. Numeric transforms use fitting data or fixed constants. The comparison against the previous model changes both inputs and architecture.

### Five candidate encoders

| Encoder | Aggregation |
|---|---|
| Pooled events | Learn a representation per share. Take the mean and maximum over the 60 slots together. Zero padding retains a signal about missing history. |
| Per-account pooling | Average only occupied slots within each account. Pool the five account vectors by mean and maximum. |
| Hypergraph | Average messages from the accounts sharing each earlier article, include its multiplicity among the five, and send that information back before per-account pooling. |
| Recurrent memory | A gated recurrent unit (GRU) reads each account's messages in time order. Pool the five final states. |
| Recurrent hypergraph | Exchange messages through earlier articles, then apply the same recurrent update. |

The hypergraph is induced by the sampled histories. Its group sizes can omit an account whose share fell outside its last 12 articles. The paired controls replace each shared article with a singleton while retaining the same input dimensions and message functions. Every candidate has a 16-dimensional event representation and a 48-unit prediction layer. Verdict models predict a binary label. Audience models retain the three-state [transition objective](architectures.md#proposal-2-predict-a-trajectory-of-audience-states) for 1, 6 and 24 hours.

## Evaluation

At the fifth distinct original sharer, predict the fake label or at least one outside returning account within 24 hours. We use the [same rolling protocol](pilot.md#training-protocol), with fit data beginning in April 2017 and a one-day embargo. For each task, sample and period, select the lowest validation log loss among the five new candidates after averaging probabilities across three seeds. The prior models are fixed comparators outside this selection. The validation window also selects checkpoints over 12 epochs. No model is selected by test score.

| Prediction period | Validation months |
|---|---|
| Jan–Mar 2018 | Nov–Dec 2017 |
| Apr–Jun 2018 | Feb–Mar 2018 |
| Jul 2018 | May–Jun 2018 |

July extends the earlier pilot by one month. The archive was inspected during engineering. July is a temporal extension within GossipCop, with no independent replication. Later months have severe label imbalance. The three sample definitions share records.

### Verdict prediction

Lower log loss is better. Differences compare the validation choice with the temporal GNN, with 95% paired weekly bootstrap intervals for January–June.

| Sample | Jan–Jun n | Temporal GNN | Selected | Difference [interval] | July n | July reference → selected |
|---|---:|---:|---:|---:|---:|---:|
| Deduplicated | 5,962 | 0.1118 | 0.0888 | −0.02304 [−0.03125, −0.01509] | 824 | 0.1291 → 0.1098 |
| Headline overlap | 3,761 | 0.1479 | 0.1192 | −0.02868 [−0.03842, −0.01934] | 565 | 0.1602 → 0.1429 |
| Ten busiest accounts removed | 5,792 | 0.1366 | 0.1064 | −0.03022 [−0.04055, −0.02109] | 778 | 0.1482 → 0.1396 |

On the main sample, validation chose recurrent memory in the first quarter, pooled events in the second, and the recurrent hypergraph in July. January–June average precision rose from 0.8904 to 0.9411 and ten-bin calibration error fell from 0.0122 to 0.0049. July average precision rose from 0.8793 to 0.9384, though calibration error increased from 0.0108 to 0.0172.

Two diagnostics check shortcut concerns. Among 1,194 test stories whose early accounts excluded the ten most active before validation, verdict loss fell from 0.4787 to 0.3681. Among 755 stories with a URL host absent from fitting data, it fell from 0.0699 to 0.0572. These tests cannot exclude collection or publisher effects. The archive's label is the prediction target. The model has no independent evidence that a claim is false.

### Audience expansion

Here the reference is the pooled-pair transition model. An outside account has prior history with no earlier article in common with any early sharer.

| Sample | Jan–Jun n | Reference | Selected | Difference [interval] | July n | July reference → selected |
|---|---:|---:|---:|---:|---:|---:|
| Deduplicated | 5,868 | 0.3186 | 0.3185 | −0.00016 [−0.00238, +0.00191] | 814 | 0.3034 → 0.2994 |
| Headline overlap | 3,714 | 0.3498 | 0.3533 | +0.00352 [+0.00018, +0.00656] | 557 | 0.3326 → 0.3379 |
| Ten busiest accounts removed | 5,693 | 0.3682 | 0.3675 | −0.00070 [−0.00444, +0.00278] | 767 | 0.3634 → 0.3573 |

On the main sample, recurrent memory was selected in every period. January–June average precision rose from 0.5445 to 0.5495 while ten-bin calibration error increased from 0.0087 to 0.0189. At one and six hours, loss was 0.1200 and 0.2333 compared with 0.1195 and 0.2331 for the earlier model. This evidence favors retaining the previous model for calibrated audience forecasts.

## What drives the improvement?

All rows are January–June log losses on the deduplicated sample. The final four rows are post-hoc [retraining checks](history_controls.py) with the validation-selected model type fixed per fold.

| Model or intervention | Verdict | Expansion |
|---|---:|---:|
| Pooled events | 0.0873 | 0.3213 |
| Per-account pooling | 0.0912 | 0.3213 |
| Hypergraph | 0.0903 | 0.3215 |
| Recurrent memory | 0.0893 | 0.3185 |
| Recurrent hypergraph | 0.0897 | 0.3184 |
| Validation choice | 0.0888 | 0.3185 |
| Zero the 11 event features, keep membership and personal summaries | 0.1004 | 0.3198 |
| Shorten the history from 12 articles to six | 0.0923 | 0.3187 |
| Remove the six article snapshot features | 0.0975 | 0.3188 |
| Shuffle event order within each account, retaining timestamps as features | 0.0888 | 0.3198 |

Removing the six snapshot features raised verdict loss by 0.00873 [0.00351, 0.01396]. The change has the same sign in all three samples and in July. This is the clearest evidence that the past audience's development helps. Shuffling sequence order had little effect on verdict prediction. It raised audience loss by 0.00138 [0.00058, 0.00218] in the main sample. The shuffled model can still infer recency from the features.

Adding shared-article messages to the recurrent model changed verdict loss by +0.00040 [−0.00025, +0.00106] and expansion loss by −0.00004 [−0.00039, +0.00030]. The simpler pooled model remains a compelling verdict baseline. Treat improvements over the older model as evidence for a richer history representation. They do not demonstrate that hypergraph connectivity is necessary.

## Reproduction

Start with the [private histories and pairs](architectures.md#scope-and-reproduction) and [CUDA environment](README.md#cuda-training-in-wsl). The three samples, two targets, three periods and three seeds yield 324 main fits and 216 control fits. The run used the RTX 5080 Laptop GPU. Predictions and incidence arrays stay outside the repository.

```sh
.venv/bin/python research/memory.py
.venv/bin/python research/history_models.py
.venv/bin/python research/history_controls.py
.venv/bin/python research/evaluate_history.py --publish
.venv/bin/python -m unittest discover -s research
npm run build
```

The first command builds the memory cache once. Use a new `--out` for subsequent training and pass the same directory via `--runs` to the controls and evaluation. The evaluator exports only aggregate scores, model names and counts. It verifies selection and split membership, and checks that outside risk never decreases. Weekly intervals use 4,000 resamples of fixed predictions. They omit model-selection and training uncertainty, cross-week dependencies and correction for multiple comparisons. We omit weekly intervals for July because it contains too few blocks.
