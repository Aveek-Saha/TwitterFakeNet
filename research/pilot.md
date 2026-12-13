# What can the first five sharers predict?

[Interactive results](https://home.aveek.io/TwitterFakeNet/#pilot) · [Study design](study.md) · [Reproduction](#reproduce)

**GossipCop, January–June 2018.** A temporal attention model improved predictions of the dataset verdict relative to a static graph model. For 24-hour audience expansion, the two models gave almost identical results. A handful of accounts were exceptionally predictive of the verdict. Treat this as a test of how the archive was assembled and how stories circulated within it. External validity remains open.

## Predictions on later stories

At the fifth distinct original sharer we predict two binary outcomes separately. The first is a fake label. The second is at least one returning account in the next 24 hours with no prior story in common with the early five. A first-time account has unknown history and does not count as outside. We require at least two early accounts with recorded history for expansion. We exclude ties across the fifth and sixth accounts for both tasks.

| Model | Verdict log loss ↓ | Verdict AP ↑ | Expansion log loss ↓ | Expansion AP ↑ |
|---|---:|---:|---:|---:|
| Training prevalence | 0.4005 | 0.1381 | 0.4195 | 0.1467 |
| Headline + URL host | 0.2505 | 0.6845 | 0.4110 | 0.2350 |
| Timing | 0.2365 | 0.6814 | 0.4183 | 0.2063 |
| Timing + personal histories | 0.1790 | 0.7739 | 0.3326 | 0.5209 |
| Add graph statistics | 0.1648 | 0.7886 | 0.3381 | 0.5103 |
| Neural baseline on those statistics | 0.1206 | 0.8535 | 0.3272 | 0.5235 |
| One hop | 0.1191 | 0.8585 | 0.3237 | 0.5316 |
| Static graph | 0.1178 | 0.8633 | 0.3233 | 0.5322 |
| Ordered paths without message ages | 0.1163 | 0.8698 | 0.3234 | 0.5321 |
| Temporal graph | 0.1114 | 0.8900 | 0.3233 | 0.5322 |

There were 820 fake labels among 5,962 stories (13.8%) and 847 stories with an outside arrival among 5,868 eligible stories (14.4%). Average precision (AP) measures ranking and depends on prevalence. Log loss uses natural logarithms and clips probabilities to [0.0000001, 0.9999999]. Without clipping, the account-removal verdict losses are 0.1435 static and 0.1365 temporal. The other five static and temporal comparisons agree to four decimal places. Temporal model Brier scores were 0.0345 and 0.0929, with ten-bin expected calibration errors of 0.0085 and 0.0160 respectively. The temporal verdict model had lower log loss than the static model in both quarters (0.1112 vs 0.1195 and 0.1116 vs 0.1156).

### How much does chronology add?

The entries below are paired differences in mean log loss, temporal minus static, with 95% percentile intervals. Negative values favor the temporal model. Each comparison uses identical test stories within its row. Sample sizes and outcomes change between rows.

| Rebuilt sample | Verdict n | Verdict difference | Expansion n | Expansion difference |
|---|---:|---:|---:|---:|
| Deduplicated | 5,962 | −0.00639 [−0.01026, −0.00254] | 5,868 | +0.00004 [−0.00010, +0.00018] |
| Headline overlap required | 3,761 | −0.00199 [−0.00317, −0.00090] | 3,714 | −0.00008 [−0.00023, +0.00008] |
| Ten busiest accounts removed | 5,792 | −0.00691 [−0.01215, −0.00155] | 5,693 | +0.00013 [+0.00002, +0.00025] |

The ordering and age controls qualify this result. On the main sample, adding message ages to ordered paths improved verdict loss by 0.00491. With headline overlap required, that improvement shrank to 0.00013 and its interval included zero. On that stricter sample the neural baseline scored 0.1456 and the temporal graph 0.1468. Their difference was inconclusive. The pilot gives little reason to prefer temporal message passing for 24-hour expansion. The static model had a small advantage after removing high-volume accounts.

## Account concentration

Rank accounts by distinct earlier stories before each validation period. At least one of the top ten was among the first five sharers of **4,757 of 5,142 real-labeled stories (92.5%) and 11 of 820 fake-labeled stories (1.3%)**. A predictor using only that yes/no indicator and smoothed training rates reached 0.1417 verdict log loss. The archive may encode syndication, publisher behavior or collection practices. These observations cannot identify automated accounts.

Two checks address different questions.

1. Among 1,194 test stories without a top-ten early account, 809 were labeled fake. The original models scored 0.5085 static and 0.4718 temporal. The label mix changes substantially. On 755 stories with a URL host absent from that fold’s fitting data, the corresponding losses were 0.0756 and 0.0666. Host names can refer to multiple publishers and vice versa.
2. Remove ten accounts selected using history before November 2017 from the entire deduplicated stream. Rebuild histories, fifth-share clocks, eligibility and targets, then retrain. Temporal verdict loss rose to 0.1360 and static loss to 0.1429. The changed samples prevent attributing the full increase to removal alone. In this replay the explorer’s presence control ranks the remaining accounts afresh.

## Audience expansion depends on how we count arrivals

The [descriptive comparison](study.md#what-changes-when-we-hold-the-number-of-arrivals-fixed) also survives all three screens. These figures use the full GossipCop timeline, conditional on at least five further returning accounts within a day and an unambiguous fifth boundary. Within each row both clocks use the same stories. Weight by the smaller label count in each shared stratum of month, early returning count and binned historical activity.

| Sample | Comparable stories | Sum of weights | Outside among next five, fake / real | Outside in 24 hours, fake / real |
|---|---:|---:|---:|---:|
| Deduplicated | 4,038 | 426 | 29.73% / 23.09% | 56.94% / 70.63% |
| Headline overlap | 2,539 | 308 | 36.32% / 27.38% | 64.86% / 74.81% |
| Ten accounts removed | 4,805 | 558 | 27.48% / 19.71% | 54.44% / 62.56% |

In the matched sample, fake-labeled stories more often reached outside among the next five returning accounts. Real-labeled stories more often reached outside over the full day. Stories with more arrivals have more opportunities to reach outside. Conditioning on growth also selects a particular subset. A useful next test is to model continued activity and the chance that the next returning account is outside separately, keeping stories that stop growing in the analysis.

## Sampling and limitations

- Of 21,251 observed stories, 274 belong to 104 conflicting families, all GossipCop. Of these, 70 share a normalized URL and long headline, 28 share a URL alone and six share a long headline alone. We retain original verdicts in the explorer. For modeling we exclude every non-singleton exact family regardless of verdict, leaving 19,534. We also remove stories in pairs with at least six distinct content words each and token Jaccard similarity of at least 0.8, leaving 19,460. Paraphrases may remain. The retrospective screen uses the whole catalog and cannot be implemented unchanged in real time.
- The stricter screen requires at least four distinct shared content words and at least 60% coverage of the headline’s content words in the linked Ahren09 post. We screen posts before picking the first per account. Across the original graph, 133,814 of 472,414 GossipCop fake-linked posts and 479,426 of 866,111 real-linked posts pass. The screen favors copied headlines, drops missing text and cannot verify meaning or endorsement. Human review of a stratified sample remains outstanding.
- Both sources contribute to historical sharing. Only GossipCop supplies supervised examples. The main window has just 102 untied PolitiFact queries and 74 eligible for expansion. GossipCop label coverage shifts sharply outside the window. From August 2018 onward 183 of 190 untied deduplicated queries have fake labels. We selected the dates after inspecting coverage. No external validation or prospective claim is implied.
- The study uses observed sharing time. Historical fact-check availability is unknown. Training assumes earlier verdicts are available after a one-day buffer. No verdict enters any graph, feature or expansion model. Data gaps can change the first five sharers or make a returning account look new. Engagement alone cannot establish exposure or causal influence.

## Training protocol

Each fold begins fitting examples in April 2017. For January–March 2018 testing, validation covers November–December 2017. For April–June testing, validation covers February–March 2018. Training precedes validation. The fifth account’s timestamp places the query. Exclude fitting and validation queries whose 24-hour horizon touches the next period. The second fold can use earlier observations from the first quarter. Histories update chronologically and freeze strictly before the query’s first share. Only the five arrival times and their accounts are exposed from the query. We do not use later profiles, followers, retweets or replies.

The headline baseline uses TF-IDF unigrams and bigrams plus one-hot URL hosts and logistic regression. Boosted trees use arrival gaps, elapsed time and calendar features, then log activity and recency for each early account, then historical overlap, breadth and article sizes. The neural baseline uses these same graph statistics in a 32-unit hidden layer. The GNNs augment this input with learned attention over neighbors in the bipartite graph, without text or learned account identities.

- Each early account supplies up to six recent stories. Each story supplies up to four other accounts. Neighbors send eight-dimensional messages. Empty neighborhoods contribute zero.
- Static neighborhoods use the frozen snapshot and omit message ages. Sampling still prioritizes recent events. Ordered paths restrict peers to those who shared before the early account shared the earlier story, with peer activity measured before that peer's share. The temporal variant adds log time gaps to those messages. One hop retains the earlier story features and blocks peer messages. All variants retain prefix timing, personal recency and summary features.
- We fit independent binary cross-entropy models using AdamW, learning rate 0.006 and batches of 512. Each seed retains its best validation loss over 12 epochs. Average probabilities over seeds 41, 42 and 43. Paired intervals resample UTC calendar weeks 4,000 times with replacement, holding the fitted ensembles fixed. The intervals omit retraining uncertainty, shared-account dependencies across weeks and model selection. They are exploratory and unadjusted for multiple comparisons.

## Reproduce

Start with the [private graph and archive](README.md) and the pinned requirements. The historical run used Python 3.14 and CPU PyTorch. New training defaults to [CUDA](README.md#cuda-training-in-wsl). The commands below explicitly reproduce the original CPU reference. Use a fresh output directory for each build. The scripts keep all intermediate files and predictions outside Git.

```sh
.venv/bin/python research/screen.py
.venv/bin/python research/neighborhoods.py
.venv/bin/python research/ablation.py
for sample in unique lexical removed; do
  .venv/bin/python research/compare.py --graph "../TwitterFakeNet-private/screen-v1/$sample"
  for task in label expansion; do
    .venv/bin/python research/pilot.py --device cpu --classic --cohort "$sample" --target "$task"
  done
done
.venv/bin/python research/score.py --publish
npm run build
```

The scoring command prints calibration, individual seed losses, quarter losses and subgroup checks. The optional `--publish` flag writes aggregate metrics to `web/pilot.js` locally. GitHub Pages deploys on a branch push.
