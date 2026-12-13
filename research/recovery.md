# Recovering the historical FakeNewsNet graph

12 December 2026 · [Original study plan](README.md) · [Revised overlap table](recovered_overlap.csv)

**The most useful source is [Ahren09/FakeNewsNet](https://huggingface.co/datasets/Ahren09/FakeNewsNet/tree/main).** Its 1.97 GB ZIP contains per-story original tweets, retweets, replies, article records and associated files. It supplied 392,918 of 394,134 missing catalog identities. The two private scrapes plus this mirror now cover **1,947,810 of 1,949,026 distinct requested IDs (99.94%)**. This measures recovery of the published ID list. It says nothing about posts missed by the original collectors.

The [official project](https://github.com/KaiDMML/FakeNewsNet) publishes a reduced catalog and explains why it withholds the full records. The [collection paper](https://arxiv.org/pdf/1809.01286) describes headline-based searches. A listed tweet can discuss a different article or dispute a claim. Preserve original labels and validate article relevance separately.

## What was recovered

| Source | Verified local comparison | Use |
|---|---|---|
| [Ahren09, revision 0d2b36a](https://huggingface.co/datasets/Ahren09/FakeNewsNet/tree/0d2b36add577e5b891de4efe7400ce1e74bf964a) | 1,944,572 distinct original tweet IDs including 1,042 outside the four CSVs. Among 1,550,612 IDs also present locally, 1,550,610 agree on both author and creation second. Two disagree on author. | Preserve local records on overlap. Keep 375,144 newly recovered, uniquely linked original events after checks. 391,530 of the 392,918 new catalog IDs have nonblank text before filtering. These reduced records contain fewer fields than the original API objects. |
| [DECOR](https://github.com/jiayingwu19/DECOR/tree/917d0334e318a9debf64f97ac75f9f49f59eabe6) | The two raw engagement CSVs yielded 1,107,418 distinct unambiguously linked tweet IDs. All author IDs shared with the private originals agree. 3,618 were missing locally, only three also missing from Ahren09. | Three extra user links with approximate time derived from the ID. These lack tweet text. A separate provenance flag permits excluding them. |
| [UPFD](https://github.com/safe-graph/GNN-FakeNews) | Checked the two user and time mapping pairs. 259,268 of 349,538 non-root nodes have an account and second found somewhere among the combined originals and retweets. | Useful independent graph comparison. An account and second alone cannot identify a post or establish whether another event is new. No UPFD nodes merged. |
| [CaioBrighenti fork](https://github.com/CaioBrighenti/FakeNewsNet/tree/0e09576f0d7cb974af4b5f4e351fe781a875d8b8/code/fakenewsnet_dataset) | Read 22,332 article records from this historical fork. It contributes 1,756 candidate bodies absent locally, including 88 absent from the other mirror too. | Cross-check body extraction and dates. Only article JSON was retained from the fork. |

**Retweets and replies.** Ahren09 has 1,272,721 distinct retweet IDs passing the initial parse and root check. All 472,115 overlaps with local retweets agree on root, author and time. This leaves 800,606 new IDs before story and time checks, or **760,807** supplemental retweets afterward. Of 424,751 distinct parsed reply IDs, **392,034** pass the supplemental screen. A reply is associated with its archived thread key. It may respond to another reply. Keep replies separate from shares and do not infer endorsement. The index skipped 208 retweet rows with a root mismatch and 17,156 malformed or incomplete reply rows. Historical retweet coverage remains unknown. The earlier 20-record cap and differing snapshot dates prevent treating observed retweets as complete cascades.

**Article bodies and dates.** The private archive had 20,332 nonblank bodies across 23,196 labeled rows. The two mirrors supply 2,383 additional candidate bodies, 1,898 at least 200 characters long. Check for paywalls, redirections, matching headlines and boilerplate. The mirrors add 1,471 candidate dates to 12,721 populated fields. Time offsets are systematic. Local dates precede Ahren09 by exactly seven hours in 5,157 cases and by 12.5 hours in 4,820 cases after rounding to 0.01 hours. Keep the raw values separate and retain first observed tweet as the experimental clock. Check original publisher metadata or dated web captures before using publication-relative windows.

## How the graph changes

Start with one record per original tweet ID from either private scrape. Join exact integer IDs to one story only. Exclude repeated tweet links, conflicting story IDs and IDs outside the catalog. For new events require an author and timestamp, compare modern IDs to [Twitter’s Snowflake clock](https://github.com/twitter-archive/snowflake/blob/snowflake-2010/src/main/scala/com/twitter/service/snowflake/IdWorker.scala) within two seconds and check agreement with DECOR when available. The threshold is a screening choice. Among local IDs at least 10¹², 1,544,445 matched exactly, 363 more were within two seconds and six were outside. Use recorded timestamps for smaller IDs. Supplemental interactions need a retained original with a timestamp no later than the interaction.

Of 392,921 new original IDs with at least a matching engagement record, 17,773 were ambiguous and one failed a further check. The resulting **375,147** additions include the three with ID-derived time. Collapse each user–article pair to its first event for the following comparison. Retweets and replies are excluded throughout.

| Measurement | Two local scrapes | With screened additions |
|---|---:|---:|
| Story IDs with usable originals | 21,016 | 21,251 |
| Distinct accounts | 450,791 | 588,846 |
| Distinct user–article pairs | 1,224,544 | 1,523,541 |
| GossipCop stories reaching five accounts | 17,164 | 17,690 |
| PolitiFact stories reaching five accounts | 643 | 668 |
| Total reaching five accounts | 17,807 | 18,358 |

Among the 17,807 previously eligible stories, 2,151 now start earlier. **9,638 (54.1%) have a different set of first five accounts.** Same-second ties are broken by account ID for this screen. Coverage can change both query membership and historical graph structure.

| Overlap minus no-overlap fake-label prevalence, percentage points | Earlier GossipCop | Revised GossipCop | Earlier PolitiFact | Revised PolitiFact |
|---|---:|---:|---:|---:|
| Unadjusted | −61.21 | −57.66 | +38.15 | +39.14 |
| Stratified by returning user count | −8.94 | −6.31 | +2.13 | −5.47 |
| Also stratified by month | −7.45 | −3.39 | +5.20 | +1.84 |

See the [old](overlap_audit.csv) and [new](recovered_overlap.csv) tables and [weighting description](README.md#a-pilot-result-that-changes-the-question). The sign of the PolitiFact estimate changes with coverage and stratification. After adding activity and host, only eight GossipCop and zero PolitiFact observations have comparable cases. These exploratory results do not establish a behavioral difference. For modeling, use the expanded original graph and compare it to the two private scrapes, holding query stories and prefixes fixed in one experiment and rebuilding prefixes in another.

## Remaining gaps and the X API

- The exported list of 1,216 IDs missing original records from both private scrapes and Ahren09 includes three with DECOR author links. All 1,216 support approximate timestamps from their IDs. There are 1,213 without even a recovered engagement record from these sources.
- 1,501 original catalog rows list no numeric tweet IDs. ID lookup cannot discover those links. A search for archived URLs would require independent relevance validation.
- No verified snapshot of who followed whom at each 2007–2018 event was found. Keep the 2022 Tweego graph retrospective. An API lookup today would describe today's network.
- X still documents [batch lookup of up to 100 posts](https://docs.x.com/x-api/posts/lookup/introduction). At its [listed price](https://docs.x.com/x-api/getting-started/pricing) of $0.005 per returned post, 1,216 returned posts would cost $6.08 in post reads across 13 requests, excluding expansions. [Access restrictions](https://docs.x.com/x-api/fundamentals/response-codes-and-errors) and post availability may prevent recovery. No X requests, credentials or purchases were used.

## Reproducibility and local files

Raw files and row-level supplemental tables stay outside Git in the private sibling folder `FakeNewsNet-recovery`. Existing archives are unchanged. The main files are `hf.zip`, `decor.tar.gz`, the extracted article folder, `candidate_originals.tsv`, `candidate_r.tsv` (retweets), `candidate_c.tsv` (replies), `candidate_articles.tsv` (body lengths and date candidates), and `missing_ids.txt`. Preserve large IDs as integers or strings. The TSVs contain identifiers and should stay private. The public mirror’s license metadata alone does not establish redistribution rights to individual posts or news stories.

To reproduce in a fresh private sibling directory, use Python 3.11+ and 7-Zip 26. Place the Ahren09 ZIP there as `hf.zip`. Extract just the two DECOR CSVs into `data/social_context_raw` and point the article script to the fork’s directory containing the two source folders. Keep the official CSV checkout at `../FakeNewsNet/dataset`. The indexers create files exclusively, so reuse existing indices for subsequent runs.

```bash
R=../TwitterFakeNet/research
python3 "$R/index_local.py" --archives /mnt/c/Users/aveek/Downloads --zip /tmp/fakenet-tools/usr/lib/7zip/7z
python3 "$R/index_mirror.py" hf.zip
python3 "$R/recovery.py"
python3 "$R/recovered_overlap.py" > revised.csv
python3 "$R/article_recovery.py" FakeNewsNet-*/code/fakenewsnet_dataset
```

SHA-256 for the two main downloads follows.

```text
c29bd69d10d7095de1cb8a7c669eaf1388c11c8b2a1cc47979fdbc92b36fc9b5  hf.zip
e8da3facb3d949e3406047025efc21e79c0e3061800f54f42bea29c7de14a9f6  decor.tar.gz
```
