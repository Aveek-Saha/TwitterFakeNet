# TwitterFakeNet

[Explore the dataset](https://aveek-saha.github.io/TwitterFakeNet/) · [Research plan](research/study.md) · [Literature review](research/literature.md) · [Graph construction](research/README.md)

Given the first five accounts observed sharing a story, what does their earlier sharing network tell us about its FakeNewsNet verdict and who will share it next?

The [neighborhood experiments](research/networks.md) test historical co-sharing walks and recent communities. A separate retrospective analysis compares the April 2022 follower graph with coverage, connection counts and shuffled links. The actual links gave no consistent improvement over counts. [Explore the follower graph](https://home.aveek.io/TwitterFakeNet/#followers) or [build the private account browser](research/networks.md#reproduction-and-private-explorer).

The [history experiments](research/history.md) compare recurrent memory, shared-article hypergraphs and simpler pooling. On the main January–June GossipCop sample, validation-selected models improved verdict log loss from 0.1118 to 0.0888. The richer history mattered more than how the accounts were connected. The earlier pooled-pair model remains competitive for predicting audience expansion.

The [pair and transition experiments](research/architectures.md) model past co-sharing and forecast audience changes at 1, 6 and 24 hours. On the main GossipCop sample, 24-hour log loss improved from 0.3228 to 0.3187. A simpler model that pooled the pair information performed equally well. [Explore the comparisons](https://home.aveek.io/TwitterFakeNet/#pilot) or see [CUDA training in WSL](research/README.md#cuda-training-in-wsl).

The [first prediction pilot](research/pilot.md) compares static and temporal graph networks on later GossipCop stories. Temporal messages helped predict dataset labels. For 24-hour audience expansion the two models were nearly tied. The original implementation remains on [master](https://github.com/Aveek-Saha/TwitterFakeNet/tree/master).

## Explore

Compare GossipCop and PolitiFact, inspect shared audiences, switch between annual and monthly event counts, and see how far stories reach after 1, 6 or 24 hours. The network groups stories by URL host and dataset label. Each edge represents accounts that shared stories in both groups. Node positions come from D3 force layout. The visualization is descriptive and cannot establish influence.

The site uses Apache ECharts, D3 and Geist. Run the explorer locally with Node 24 or newer.

```sh
npm ci
npm run build
python3 -m http.server 8080 --directory dist --bind 127.0.0.1
```

Open [localhost](http://127.0.0.1:8080/). The static build also works directly from `dist/index.html`. GitHub Actions builds and publishes the site when its sources change on `research/gnn-sharing`.

## Data boundaries

The [recovery audit](research/recovery.md) documents the original catalog, historical scrapes and supplemental sources. The current graph includes 21,251 stories and 3,525,594 recorded events. The 1,374,101 accounts include original authors, retweeters and respondents. Only original shares enter the audience analysis.

No private dataset is needed to build the site. The checked-in chart summaries contain grouped statistics and host names. Keep all input archives, row-level records and Parquet exports outside the checkout. The Pages workflow uploads just the static website, local fonts and dependency licenses.
