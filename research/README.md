# When does sharing history help identify a false story?

Start with the [temporal GNN questions and path audit](temporal_questions.md). The first test is whether messages from other users improve prediction, and why prior audience overlap shows opposite associations in the two datasets.

**Primary question.** Given the first five distinct accounts we observe sharing a previously unseen story, does their prior network of shared stories help predict its FakeNewsNet verdict beyond the headline, publisher, activity and individual histories of those accounts?

The original project assigned one label to an account from all of its shares. Here an account can share stories with different verdicts. Each prediction concerns one article, and the prediction time is explicit. Sharing can include criticism or debunking. The estimates apply to stories captured by FakeNewsNet, with no claim about endorsement or all news on Twitter.

## Questions in priority order

1. **Does the network add anything beyond who shared the story?** Compare the same five people represented independently, with simple overlap statistics, and with a GNN over their prior sharing histories. A gain over the first comparison alone could be explained by a handful of shared neighbors.
2. **Can the network help when a user has little history?** At a quarterly cutoff, estimate the probability that a returning user's first observed share of a new story next quarter carries a fake label. Condition on such a share occurring. Separate users with one or two prior stories from those with three or more. Use a two-hop user → earlier story → other user neighborhood, excluding the target story. Compare against activity, prior topic mix, and a model of the user's own sequence. Give unseen users a separate baseline because they have no graph history. This is the closest successor to the original question.
3. **How early does the network become informative?** Compare one, three, five and ten distinct sharers. On the same set of stories reaching ten, measure the change with more observations. Separately report what fraction of all stories reach each threshold and how long it takes. Repeat at fixed time horizons so low-volume stories are represented too.
4. **Does the graph capture anything beyond topic and publisher?** Evaluate within PolitiFact and GossipCop separately, hold out publisher domains, and test transfer in both directions. Train a probe to predict the dataset source from frozen graph representations. Strong source prediction warrants closer inspection. It cannot alone prove the model is taking a shortcut.
5. **Do following and co-sharing networks encode different patterns?** On the same users compare separate and combined relation types in a relational GNN. Try both directions of following and test whether they add information after controlling for activity and shared topics. This is a retrospective association study. The April 2022 follow snapshot postdates the observed 2007–2018 tweets. Exclude it and 2022 profiles from historical forecasts.

## A first experiment that can fail informatively

Build a timestamped bipartite graph with users and stories as nodes. Each edge records the first observed share of a story by a user. Use original matched tweets first. Test retweets separately because the collection is capped and uneven. Group equivalent URLs, near-duplicate headlines and repeated claim matches before splitting. Exclude tweet IDs with ambiguous article matches and conflicting article IDs.

For a candidate story, freeze the graph immediately before its first observed share. A two-layer GraphSAGE model aggregates prior activity and earlier story features into user representations. Pool the first five users' representations without regard to order and combine them with the candidate headline. The two-hop path lets the model see who else shared the same earlier stories. Use only time-appropriate features. Fit transformations and learn parameters on training data only. Withhold future edges, later sharers, eventual volume, source folder, verdict, and full-period user statistics. The primary model also omits prior verdicts since their publication dates are unknown.

| Comparison | What it tests |
|---|---|
| Headline, domain, time to five shares and calendar information | How much is predictable without user identity or connections? |
| Add independently pooled user history features | Does knowing the early audience help? |
| Add degree, pairwise overlap and shared-neighbor counts | Do simple graph summaries suffice? |
| Add learned historical neighborhoods | Is there value in message passing beyond those summaries? |
| Retrain on shuffled historical edges preserving user activity, story popularity, broad topic and time windows | Does the gain depend on who actually shared what? |

Keep candidate inputs, history horizon, tuning effort and test stories fixed. Shuffle only historical edges available before the relevant cutoff. Use a temporal GNN as the main encoder and a static history graph as an order control. Compare it with time-decayed pooling so recency alone has a fair baseline.

**Evaluation.** Use rolling chronological windows with a separate validation period. Split by first observation of a story family, require the fifth share to occur within the scoring period, and train only on earlier examples. Measure average precision alongside prevalence, Brier score and calibration. Report paired differences with uncertainty clustered by story family. For next-share prediction, also account for repeated users and many users sharing the same story. Check whether one publisher, one prolific account or one viral story explains the gain.

**Decision rule.** A convincing structural result improves on independent pooling and simple graph summaries across time windows and weakens under edge shuffling. If gains disappear within source or on unseen publishers, report where they fail. If pooled histories match the GNN, the audience may still be informative while the additional value of network structure remains unproven.

## Scope

This is a retrospective experiment using archived labels. The first observed tweet can be much later than publication, and a tweet ID match does not guarantee endorsement or even a correct article match. Manually check a stratified sample of the tweet–story links before modeling. Unobserved shares and missing retweets prevent reliable claims about exposure, transmission paths, or causal influence.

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
