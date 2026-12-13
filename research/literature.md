# What changed in graph-based misinformation research?

Literature review for the [research agenda](study.md), updated 12 December 2026. This is a targeted review of 49 works, including 7 preprints or technical reports. I searched by dataset, task, method and evaluation failure across journal pages, conference proceedings, ACL Anthology, arXiv and author copies. I prioritized direct FakeNewsNet studies, controlled comparisons and methods applicable to timestamped user–article observations. Coverage is selective. Some entries rely on abstracts or publication records. The last column combines the paper’s contribution with its implications for this project. Published papers sometimes link to open versions.

## Read these results together

| Evidence | What was actually tested | Why it changes this study |
|---|---|---|
| [SEAGEN, Tables 1–2](https://jianzhongqi.github.io/assets/pdf/PAKDD2023_FakeNewsDetection.pdf) | Reports 93.0% accuracy and 0.929 fake-class F1 under five-fold evaluation on 4,168 FakeNewsNet examples, 2,079 and 2,089 in the two classes. | Useful evidence for modeling event timing. The original two-scrape five-account cohort is 19% fake-labeled. That published accuracy is unsuitable as a target here. |
| [DECOR](https://bhooi.github.io/papers/decor_kdd23.pdf) | Learns to reweight an article graph using degree information on the same two sources. | The nearest published control for co-engagement. Test how much structure helps after accounting for both article popularity and the opportunity to observe users. |
| [Karn & Jensen](https://arxiv.org/abs/2512.06638) · preprint | Feature-only predictions were often within 1–2 percentage points of GNNs on their per-article graphs. Randomizing edges did little. | Reproduce the control on histories spanning **many** articles. A shared earlier story connects accounts even when the current cascade is shallow. |
| [SSPC](https://aclanthology.org/2026.emnlp-main.1279/) | Learns when propagation helps on multimodal graphs using out-of-fold predictions and semantic signals. | A learned switch alone would be a weak novelty claim. Test whether missing history explains when messages fail and whether the rule survives a change in coverage. |
| [T-HetTransformer, Table III](https://arxiv.org/html/2612.17165v1) · preprint posted 10 December 2026 | Reports 85.60% macro-F1 versus TGN’s 79.40% on PolitiFact one hour after publication with a chronological split. | Our clock starts at first observed tweet. Publication time, eligible stories, text and profile access all need harmonization. Treat this as a reproduction candidate. |

**Why the newest result is hard to reproduce directly.** [T-HetTransformer’s Table I](https://arxiv.org/html/2612.17165v1) lists 1,056 PolitiFact and 22,140 GossipCop stories, matching the row totals of the four original CSVs. The [original two-scrape screen](recovery.md) retains 769 and 20,247 respectively with usable observations. At five accounts those become 643 and 17,164. Even with identical catalogue totals, a one-hour publication-based benchmark would need an explicit rule for missing dates and zero-tweet stories. The [original dataset paper, Table 2](https://arxiv.org/pdf/1809.01286) lists only partial article timestamp coverage.

**Where the evidence stops.** I found no directly comparable leaderboard for the first five distinct users, history frozen before first observation, deduplicated claim families and strict chronological transfer. The numbers above come from the authors. I have not independently replicated them. A result on link prediction, rumor classification or full cascades cannot rank methods for this setup. A claim of novelty would require updating the search before submission.

**Which models to prioritize.** Start with an independent history encoder, simple degree-corrected overlap and a depth-limited [TGAT](https://arxiv.org/abs/2002.07962) variant. Use [TGN](https://arxiv.org/abs/2006.10637) as the recurrent reference. If the effect survives, select one challenger based on the failure observed. Try [DyGFormer](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d611019afba70d547bd595e8a4158f55-Abstract.html) for repeated audience encounters, [SALoM](https://proceedings.neurips.cc/paper_files/paper/2025/hash/20f94998511f25bb6378cae0e098bc46-Abstract-Conference.html) or [CTDG-SSM](https://proceedings.mlr.press/v306/raghuvanshi26a.html) for long memory, and the recent heterogeneous transformer if its required modalities are available. Reuse the same query head and information budget. Running every architecture would dilute the main test.

## Annotated reading list

### Social graphs, early prediction and incomplete cascades

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [Beyond News Contents (TriFN)](https://www.cs.emory.edu/~kshu5/files/wsdm_2019_fake_news.pdf) | WSDM 2019 | Jointly models news, users and publishers. A model using all three needs separate publisher and audience controls. |
| [FakeNewsNet](https://doi.org/10.1089/big.2020.0062) | Big Data 2020 | Defines the two collections and their social context. The [collection procedure](https://arxiv.org/pdf/1809.01286) uses headline searches for engagements. Audit whether tweets refer to the same claim, link directly to the article or challenge it. |
| [FANG](https://arxiv.org/abs/2008.07939) | CIKM 2020 | Connects publishers, articles and users in a graph that can embed unseen items. A strong conceptual precedent for crossing article boundaries. |
| [Early differences in spreading](https://link.springer.com/article/10.1140/epjds/s13688-020-00224-z) | EPJ Data Science 2020 | Examines early repost patterns in other networks. An ordered list of matching tweets has weaker transmission information than a repost cascade. |
| [User Preference-aware Fake News Detection](https://arxiv.org/abs/2104.12259) | SIGIR 2021 | Uses past user preferences with propagation. Hold individual histories constant when testing peer messages. Our archive covers a filtered slice of activity. |
| [Temporally evolving GNN (TGNF)](https://www.sciencedirect.com/science/article/pii/S0306457321001965) | Information Processing & Management 2021 | Models evolving propagation. Use a snapshot baseline if adding timestamped retweets. |
| [Continually improving social context](https://aclanthology.org/2022.acl-long.97/) | ACL 2022 | Enriches relations among news, sources and users. Build inferred edges inside each historical cutoff and test each relation separately. |
| [MuMiN](https://mumin-dataset.github.io/) | SIGIR 2022 | A multilingual heterogeneous graph linking fact-checked claims to Twitter discussions. A possible independent replication if accessible timestamps and repeated users support the same task. Claim and article labels differ. |
| [SEAGEN](https://jianzhongqi.github.io/assets/pdf/PAKDD2023_FakeNewsDetection.pdf) | PAKDD 2023 | Combines fine-grained graph updates with a neural Hawkes process. Include an arrival-time model so a GNN cannot win simply by measuring bursts. |
| [DECOR](https://bhooi.github.io/papers/decor_kdd23.pdf) | KDD 2023 | Learns degree corrections in an article graph connected through user engagement. Compare against this idea using only prefix degrees and historical edges. Degree correction itself is established. |
| [Challenges in Pre-Training GNNs](https://aclanthology.org/2024.lrec-main.267/) | LREC-COLING 2024 | The tested transfer methods did not significantly improve over training from scratch. Evaluate pretraining under limited labels and source shift with identical compute budgets. |
| [FGDGNN](https://aclanthology.org/2025.findings-acl.296/) | Findings of ACL 2025 | Models changes within and between rumor graph snapshots. A useful order control where enough events exist. Rumor-thread labels and FakeNewsNet article labels answer different questions. |
| [InfoPDF](https://ijcai.org/proceedings/2026/0279.pdf) | IJCAI 2026 | Denoises generated propagation evidence for incomplete graphs. First measure sensitivity to removing real observations. Keep generated interactions outside the historical record. |
| [SSPC](https://aclanthology.org/2026.emnlp-main.1279/) | EMNLP 2026 | Uses noisy semantic pseudo-labels and a cross-fitted gate to calibrate propagation. Test whether observable history coverage alone tells us when to trust peer messages. |

### People, communities and future diffusion

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [Virality Prediction and Community Structure](https://arxiv.org/abs/1306.0158) | Scientific Reports 2013 | Links spread between communities to future popularity. Estimate communities from pre-story history only. |
| [Can Cascades Be Predicted?](https://cs.stanford.edu/people/jure/pubs/cascades-www14.pdf) | WWW 2014 | Forecasts further growth given initial adoption. Compare equal audience sizes and equal elapsed times separately. |
| [Temporal Graph Analysis of Misinformation Spreaders](https://aclanthology.org/2022.textgraphs-1.10/) | TextGraphs 2022 | Models evolving relations to identify recurring sharers. A close predecessor to the original goal. Forecast the next observed event to allow the same person to have different outcomes. |
| [FACTOID](https://aclanthology.org/2022.lrec-1.345/) | LREC 2022 | Provides user-level credibility and political bias information on Reddit. Useful for reviewing label construction and separating bias from veracity. |
| [Who Shares Fake News?](https://doi.org/10.1177/00222437241281873) | Journal of Marketing Research 2025 | Uses cues from earlier posts to distinguish sharers. Test how well a model can do with personal history alone before adding neighbors. |
| [Co-sharing and misleading narratives](https://www.nature.com/articles/s41562-025-02223-4) | Nature Human Behaviour 2025 | Shows how even mainstream reporting can be used in misleading narratives. Article truth and intent in a particular post can diverge. |
| [Tracking evolving communities in fake news cascades](https://www.nature.com/articles/s41598-026-35175-4) | Scientific Reports 2026 | Studies community evolution within cascades. Shift the prediction to future recruits from outside a pre-existing audience across articles. |
| [Network structure and misinformation co-sharing](https://scholars.cityu.edu.hk/en/publications/unveiling-the-impact-of-network-structure-on-misinformation-co-sh/) | Online Information Review 2026 | Examines co-sharing across account types. Test whether high-volume accounts dominate overlap. Avoid assigning bot labels from activity alone. |

### Generalization and measurement

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [Hidden Biases in Unreliable News Detection Datasets](https://aclanthology.org/2021.eacl-main.211/) | EACL 2021 | Motivates publisher-held-out and within-source testing to separate sampling artifacts from generalization. |
| [SSA](https://aclanthology.org/2025.emnlp-main.744/) | EMNLP 2025 | Examines semantic contamination in LLM-based detection. Keep a train-only lexical reference and report modern frozen text models separately. |
| [Cross-domain rumor detection with test-time adaptation](https://aclanthology.org/2025.emnlp-main.407/) | EMNLP 2025 | Separates an adaptation opportunity from pure transfer. Declare access to unlabeled target data and never tune on target verdicts. |
| [Yesterday’s News](https://aclanthology.org/2026.cl-2.6/) | Computational Linguistics 2026 | The misinfo-general benchmark separates event, topic, publisher and temporal shifts among others. Use separate stress tests. Its distant labeling differs from this task. |
| [An Experimental Comparison of Fake News Detection Approaches](https://doi.org/10.1016/j.ins.2026.123407) | Information Sciences 2026 | Compares 12 text approaches on ten datasets. Strong text references are essential, and harmonizing labels can hide different tasks. |

### Temporal learning and interventions

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [TGAT](https://arxiv.org/abs/2002.07962) | ICLR 2020 | Time-aware attention over sampled earlier neighbors. Start with a depth-limited implementation so two-hop and three-hop tests are interpretable. |
| [Better evaluation for dynamic link prediction](https://arxiv.org/abs/2207.10128) | NeurIPS 2022 | EdgeBank shows how much repeated interactions can explain. Exact user–story repeats are removed here. Test recurring audience pairs and simple activity counts instead. |
| [DyGFormer](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d611019afba70d547bd595e8a4158f55-Abstract.html) | NeurIPS 2023 | Uses neighbor co-occurrence and patches of event histories. Compare a sequence model given the same overlaps. A new story has no history, so pool early user histories explicitly. |
| [CTAN](https://proceedings.mlr.press/v235/gravina24a.html) | ICML 2024 | Targets long-range propagation in continuous time. Compare with a short history and an equal number of sampled events. |
| [SALoM](https://proceedings.neurips.cc/paper_files/paper/2025/hash/20f94998511f25bb6378cae0e098bc46-Abstract-Conference.html) | NeurIPS 2025 | Structure-aware short and long memory updates. Test whether stale neighborhood information hurts after topic change. |
| [Over-squashing in spatiotemporal GNNs](https://proceedings.neurips.cc/paper_files/paper/2025/hash/30cdb8f140341beda5f7a8767a4b102d-Abstract-Conference.html) | NeurIPS 2025 | Studies compression of distant information. Count usable paths and intervene on messages before interpreting poor long-range performance. |
| [CoDy](https://proceedings.mlr.press/v267/qu25b.html) | ICML 2025 | Finds changes in past graph events that alter predictions. Compare to random removals matched by age and degree. |
| [TemGX](https://proceedings.iclr.cc/paper_files/paper/2026/hash/36bc2989d4b3371654fce3cb9a1a6889-Abstract-Conference.html) | ICLR 2026 | Post-hoc temporal subgraph explanations. Check stability across seeds, then test whether retraining without highlighted channels hurts. |
| [CTDG-SSM](https://proceedings.mlr.press/v306/raghuvanshi26a.html) | ICML 2026 | Combines state-space memory with graph structure for long-range representation. Try if older histories help beyond recent event counts. |
| [Text2Edge](https://proceedings.mlr.press/v318/holagh26a.html) | Canadian AI 2026 | Integrates language into temporal link prediction. Relevant for a text-conditioned encoder, subject to identical feature availability across baselines. |

### Benchmarks and reproducibility

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [Temporal Graph Benchmark](https://proceedings.neurips.cc/paper_files/paper/2023/hash/066b98e63313162f6562b35962671288-Abstract-Datasets_and_Benchmarks.html) | NeurIPS 2023 | Provides temporal splits and evaluation protocols. This project predicts article labels, so ranking sampled negative edges would answer another question. |
| [TGB 2.0](https://proceedings.neurips.cc/paper_files/paper/2024/hash/fda026cf2423a01fcbcf1e1e43ee9a50-Abstract-Datasets_and_Benchmarks_Track.html) | NeurIPS 2024 | Extends benchmarking to multiple relation types. Preserve direction and timing when adding relations. |
| [TGB-Seq](https://proceedings.iclr.cc/paper_files/paper/2025/hash/db5ca61dbc08cf5143c05ad2d1b0b2ca-Abstract-Conference.html) | ICLR 2025 | Challenges models on sequential structure beyond repeated edges. Include an order perturbation with the underlying graph held fixed. |
| [MiNT](https://proceedings.neurips.cc/paper_files/paper/2025/hash/c5548168cb7324f714365a971dfe76d1-Abstract-Datasets_and_Benchmarks_Track.html) | NeurIPS 2025 | Evaluates temporal network transfer. Use ID-free features and specify allowed target history separately from target labels. |
| [TGM](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d978cd64d598bbaf6a2fff1d6864d601-Abstract-Conference.html) | ICLR 2026 | A modular temporal learning library. A candidate implementation aid once strict timestamp and batching tests pass. |

### Preprints and technical reports

| Work | Publication or status | Relevance and design implication |
|---|---|---|
| [Temporal Graph Networks (TGN)](https://arxiv.org/abs/2006.10637) | arXiv 2020 | Foundational event memory and message framework. Memory may already encode many hops. Reset and replay states before interpreting interventions. |
| [Karn & Jensen on GNN evaluation](https://arxiv.org/abs/2512.06638) | arXiv 2025 | Five GNNs versus a feature-matched MLP on shallow article graphs. Edge randomization had little impact relative to feature shuffling. Direct motivation to test a different graph construction. |
| [From Veracity to Diffusion](https://arxiv.org/abs/2512.02552) | arXiv 2025, revised 2026 | Compares veracity with virality on EVONS and FakeNewsNet. Treat audience expansion as a separate forecast with its own denominator. |
| [Temporal graph Shapley values](https://arxiv.org/abs/2604.24078) | arXiv 2026 | Possible attribution method for groups of historical events. Check explanations against channel removal and account for correlated events. |
| [Feature-induced information flow](https://arxiv.org/abs/2606.27201) | arXiv 2026 | Useful for investigating what attributes travel along a path. Distinguish the path used from the model’s incremental utility. |
| [Point-in-time audit of TGB node affinity](https://arxiv.org/abs/2611.30289) | arXiv November 2026 | Questions the timing of available inputs on another benchmark. Audit timestamps of labels, feature extraction, memory updates and evaluation separately here. |
| [T-HetTransformer](https://arxiv.org/html/2612.17165v1) | arXiv December 2026 | Continuous-time heterogeneous transformer for early detection on PolitiFact, GossipCop and PHEME. Closest recent architectural comparator. Verify cohort, code, publication times and available interactions before comparing. |
