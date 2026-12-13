# Do the first five sharers reach beyond their usual neighbors?

[Explore follower neighborhoods](https://home.aveek.io/TwitterFakeNet/#followers) · [Compare models](https://home.aveek.io/TwitterFakeNet/#pilot) · [Earlier history experiments](history.md)

**Historical sharing patterns remain the useful starting point.** On the main sample, adding wider co-sharing neighborhoods gave a small, uncertain improvement for GossipCop verdicts. It barely changed audience expansion forecasts. In a separate retrospective analysis, follow links sometimes helped relative to shuffled links. Across all six July comparisons, knowing connection counts and coverage gave lower loss than adding the actual links.

## Which graph do we have?

The archived Tweego files are dated April 2022. Original posts end in 2018. A follow link could have formed before or after either account shared a story. Accounts may also have disappeared, unfollowed or changed privacy settings. The archive contains no edge creation times.

We [parsed](follow_lists.py) 53,332,762 entries from 15,163 lists in `dataset_tweego/all`. Removing self-links and duplicates left 53,332,713 directed edges. A list belongs to the account **doing the following**. Lengths were within 10% of the corresponding profile's `friends_count` for 15,095 owners and of `followers_count` for only 2,801. There were 5,440 and 1 exact matches respectively. An archived empty list (134 owners) and an unavailable list are separate observations. Neither guarantees zero actual connections.

| View | Accounts | Directed links |
|---|---:|---:|
| Private neighborhood browser, owners plus original sharers appearing on a retained edge | 236,742 | 7,496,420 |
| Network among owners, summarized on the public site | 15,163 | 1,708,076 |

Of 588,846 original sharers, 11,976 have lists and 233,256 appear as a target of an observed link. Incoming counts measure followers **among list owners**. The private view retains destinations that are owners or original sharers. It omits unrelated destinations and isolated non-owner sharers. The model keeps those isolated sharers as nodes. All retrospective samples use this same destination universe, including the sample where ten accounts are removed from the sharing stream.

In the owner network, 674,884 arrows have an observed reverse arrow. For the public [community graph](follow_graph.py), we use [Leiden](https://www.nature.com/articles/s41598-019-41695-z) with modularity on the undirected projection, weighting a reciprocal connection twice. The six groups with at least 25 members have 5,979, 3,303, 2,215, 1,867, 1,583 and 27 members. Other pools 189 accounts. Directed counts between groups need at least ten links and five distinct endpoints on each side. These groups describe the collected sample. They have no assigned political or demographic meaning.

## What does “outside” mean socially?

The [expansion outcome](audience.py) uses earlier sharing behavior alone. An outside account had shared before but had no prior story in common with any of the first five. Could those accounts still be socially connected?

We [reconstructed](arrival_links.py) the first arrival of each later original sharer within 24 hours of the fifth share on 5,868 deduplicated GossipCop stories in January–June 2018. We verified all three counts against the original outcomes for every story. For each arrival with a nonempty list, we checked for at least one arrow **from the arrival to a member of the first five**.

| Arrival type | All arrivals | With lists | Matches | Actual | Other stories | Excess in percentage points, weekly 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Outside | 7,731 | 1,208 | 88 | 7.28% | 5.01% | +2.27 [−0.36, +6.54] |
| Prior co-sharer | 156,314 | 7,914 | 520 | 6.57% | 4.20% | +2.37 [+1.24, +3.61] |
| No earlier history | 10,664 | 294 | 20 | 6.80% | 3.15% | +3.65 [+0.33, +7.83] |

For each covered arrival, hold that account fixed and compare it with the first five on every other story in the same cutoff month with covered arrivals of that type. Exclude groups containing the focal account. Weight each alternative story by its number of covered arrivals of that type. This preserves the prominence of frequently seen early sharers. The comparison leaves topics, publication sources and shared interests uncontrolled. It is descriptive.

The 88 outside matches involve **86 accounts on 48 stories**, out of 956 distinct covered outside accounts. For prior co-sharers, one account contributed 103 of 520 matches. Giving every covered account equal weight changes the actual rates to 7.96%, 12.85% and 7.43% respectively. In the reverse direction, 60 of 5,656 outside arrivals had at least one early account following them among stories with a nonempty early list. These are different denominators. The outside excess is uncertain and none of the comparisons establishes exposure, influence or when ties formed.

## What do the wider neighborhoods add to prediction?

We keep the [rolling evaluation](history.md#evaluation), with Jan–Mar, Apr–Jun and July 2018 as successive test windows. We reuse the [pooled history encoder](history_models.py) for verdicts and the recurrent encoder with [three-state transitions](architectures.md) for expansion. We chose these after examining the earlier experiments. The evaluation remains exploratory, including July.

The [new model](network_models.py) uses precomputed graph filters inspired by [SIGN](https://arxiv.org/abs/2004.11198). For each early sharer, a shared linear layer and SiLU combine the channels into 12 values. Their mean and maximum across the first five augment the prediction layer. The nine variants share dimensions, seeds and training procedure. Inactive channels are zeroed after standardization on fitting data. We fit 486 models on the RTX 5080 Laptop GPU across three samples, two tasks, three periods and three seeds. Validation loss selects checkpoints and we average seed probabilities before evaluation.

### Historical inputs

The [monthly cache](diffusion.py) uses shares strictly before 00:00 UTC on the first day of the story's first observed month. The original history encoder still uses events up to the instant before the first post. Both sources contribute to history. Only GossipCop supplies prediction targets.

- **No monthly inputs** controls for the changed prediction layer and initialization.
- **Monthly activity** adds history availability, volume, recency, shares in the preceding 7 and 60 days as fractions of activity, early participation, delay, audience size and the number of other participants who did not arrive earlier. Simultaneous sharers have equal rank.
- **Walks** average these features from accounts to stories and back once and twice. Each step averages over the receiving node's neighbors, including paths returning to the same account.
- **Communities** use a new Leiden partition of the preceding 60 days of account–story edges each month. Features summarize group activity, membership availability, group size, same-group count and diversity among the five. The model receives no community IDs.
- **Both** combines walks and communities with monthly activity.

The cache begins in January 2017. Earlier story starts have zero raw monthly features and zero follow messages, even when the fifth share arrives later. This affects 63 verdict and 26 expansion cases in the main January–June tests. Retrospective coverage and degree remain available. Historical channels receive no follower features or profile fields.

### Retrospective inputs

Each of the four variants starts with both historical graph features. **Coverage** adds flags for list availability, nonempty list and any observed incoming link. **Counts** adds log-transformed full and retained outgoing degree and observed incoming degree. **Observed links** adds separate means of historical activity over followers and followed accounts and direct in/out counts among the five. **Shuffled links** replaces the edge destinations by one random permutation, preserving every outgoing and incoming count and missing-list pattern. This control permits repeated links and self-loops. Its uncertainty across random networks remains unmeasured.

Only 3,726 of 29,810 early account positions in the main verdict sample have lists. Of 5,962 stories, 3,242 have at least one list, 419 have at least two and none have five. For expansion, 3,214 of 5,868 stories have at least one list. The retrospective model can still receive incoming messages for an account without a list. Coverage itself may encode collection and survivorship effects.

## Results

Log loss on the main deduplicated sample, lower is better. The first six rows are available from the historical stream. The last four require the later snapshot.

| Model | Verdict Jan–Jun | Verdict July | Expansion Jan–Jun | Expansion July |
|---|---:|---:|---:|---:|
| Earlier pooled events / recurrent memory | 0.0873 | 0.1121 | 0.3185 | 0.2994 |
| No monthly inputs | 0.0887 | 0.1123 | 0.3176 | 0.2994 |
| Monthly activity | 0.0875 | 0.1102 | 0.3176 | 0.2983 |
| Activity + walks | 0.0871 | 0.1095 | 0.3175 | 0.2997 |
| Activity + communities | 0.0861 | 0.1122 | 0.3174 | 0.2983 |
| Both graph features | 0.0860 | 0.1113 | 0.3178 | 0.2984 |
| 2022 coverage | 0.0864 | 0.1058 | 0.3171 | 0.2982 |
| 2022 counts | 0.0859 | 0.1043 | 0.3182 | 0.2973 |
| 2022 shuffled links | 0.0867 | 0.1060 | 0.3188 | 0.2997 |
| 2022 observed links | 0.0848 | 0.1065 | 0.3175 | 0.2995 |

For the first two quarters, 820 of 5,962 stories carried a fake label and 847 of 5,868 reached an outside account. July had 140 of 824 and 127 of 814 respectively. For January–June, average precision with both historical graph features was 0.9446 for verdicts and 0.5451 for expansion. Adding the later links gave 0.9462 and 0.5472. The dataset verdict measures the catalog label. It does not establish a sharer's intent or the truth of an arbitrary new claim.

### Do links add anything beyond simple activity?

Paired January–June changes in log loss, with 95% weekly intervals. Negative values favor the first model.

| Difference | Verdict | Expansion |
|---|---:|---:|
| Both historical graph features minus activity | −0.00156 [−0.00350, +0.00028] | +0.00025 [−0.00118, +0.00161] |
| Observed links minus both historical graph features | −0.00113 [−0.00342, +0.00101] | −0.00036 [−0.00177, +0.00100] |
| Observed links minus counts | −0.00110 [−0.00330, +0.00085] | −0.00068 [−0.00194, +0.00056] |
| Observed links minus shuffled links | −0.00188 [−0.00484, +0.00074] | −0.00131 [−0.00271, −0.00012] |

Shuffling worsened expansion loss relative to the observed graph. The coverage-only model also beat the shuffled version. A noisy graph can degrade a useful representation. The more informative test is whether the observed graph consistently beats counts alone.

| Sample and task | Observed minus counts, Jan–Jun | Observed minus counts, July |
|---|---:|---:|
| Deduplicated verdict | −0.00110 | +0.00220 |
| Headline overlap verdict | +0.00179 | +0.00132 |
| Ten busiest accounts removed, verdict | −0.00047 | +0.00598 |
| Deduplicated expansion | −0.00068 | +0.00221 |
| Headline overlap expansion | +0.00125 | +0.00359 |
| Ten busiest accounts removed, expansion | −0.00012 | +0.00032 |

The most promising historical contrast was verdict prediction after removing the ten busiest accounts. Adding both graph features to activity changed loss by −0.00382 [−0.00703, −0.00054], then +0.00030 in July. That reversal warrants caution. The next historical test should compare recent community turnover with activity on new time periods and unseen publishers. A stronger follower study would need an independently dated pre-story network or repeated snapshots.

Intervals resample calendar weeks 4,000 times with predictions and comparison rates held fixed. They omit training uncertainty, cross-week dependence from repeated accounts and adjustment for multiple comparisons. The samples overlap. July has too few weeks for a useful interval. The [public tables](https://home.aveek.io/TwitterFakeNet/#pilot) show each sample separately under Historical diffusion and 2022 followers.

## Reproduction and private explorer

Use the [CUDA environment](README.md#cuda-training-in-wsl), [private graph](README.md#graph-v1) and [history results](history.md#reproduction). Run from the checkout with 7-Zip 26 available as `7z` or specify `--zipper`. Fresh caches and runs use private sibling directories.

```sh
archive=/mnt/c/Users/aveek/Downloads/dataset_tweego.7z
.venv/bin/python research/follow_lists.py "$archive"
.venv/bin/python research/follow_lists.py "$archive" --audit-profiles
.venv/bin/python research/follow_graph.py --publish
npm ci
npm run build
.venv/bin/python research/local_follow.py
OPENBLAS_NUM_THREADS=2 .venv/bin/python research/diffusion.py
.venv/bin/python research/network_models.py
.venv/bin/python research/evaluate_network.py --publish
.venv/bin/python research/arrival_links.py --publish
.venv/bin/python -m unittest discover -s research
npm run build
```

Open `../TwitterFakeNet-private/following-v1/neighborhood.html` locally. Search by numeric Twitter ID or local number prefixed with #. Select a neighbor to recenter, filter by direction, or inspect confirmed mutual links. The offline file embeds account IDs even when the display hides them. Keep it private. The public build includes only group counts and aggregate results. The `--publish` flags refresh aggregate JavaScript files on disk.
