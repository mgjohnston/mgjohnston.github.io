---
layout: post
title: "A bootstrap approach is a superior statistical method (revisited)"
categories: [science, ai]
tags: [statistics, bootstrap, plasmodesmata, claude]
image: /images/bootstrap-revisited.png
---
*Six years ago this month, Christine Faulkner and I published a statistical test for the cell counts our lab collected. I asked Claude to reassess it. The paper's warning holds, but on whole numbers our test is far more cautious than we said.*

<div class="tldr" markdown="1">
**TL;DR**

- In 2021 we showed that the Mann-Whitney-Wilcoxon (MWW) test finds "differences" between groups that have the same median, and proposed a bootstrap test of the medians instead. That part holds: on real layer counts with equal medians, MWW calls a difference 48% of the time at 100 samples a group, and the bootstrap 2%.
- Our simulations drew decimals from smooth curves, but the test is used on counts of cells. On counts, with nothing to find, it gives a false positive 0.5% of the time at 100 a group, where it should give 5%.
- The caution costs real findings. Where the medians truly differ (5 cells against 8), the bootstrap spots it 60% of the time at 100 a group, against 93% for MWW.
- So on counts our test is safer than MWW, and weaker.
</div>

During my PhD in the Faulkner lab, we measured how well plant cells are connected by making a single cell produce GFP, a fluorescent protein, and counting how many cells it had spread to through the [plasmodesmata](/WhyDoCellsCommuicate/). The counts are whole numbers, they are skewed, and their shape changes between treatments. Most studies compared them with the MWW test.

In [our letter to New Phytologist](/Bootstrap/), we pointed out that MWW asks whether two distributions are the same, not whether their medians are, and offered an R function, `medianBootstrap`, that tests the medians directly. A bootstrap resamples your own data, with replacement, thousands of times to see how far the difference in medians moves by chance.

Six years on, I asked Claude to reassess it. It rewrote the test in C and then did the one thing the paper didn't: it ran the simulations on counts.[^code]

## The warning about MWW holds

![Three panels of how often each test gives p below 0.05 as the samples in each group rise from 10 to 100. With no difference at all, MWW stays near 5%, Mood's median test rises from 1.8% to 4.4% and the median bootstrap falls from 1.6% to 0.5%. With the same median but different shapes, MWW rises from 8% to 48%, Mood's reaches 9.6% and the bootstrap stays near 2%. With a real difference in medians, MWW reaches 93%, Mood's 89% and the bootstrap 60%]({{ site.baseurl }}/images/bootstrap-revisited.png)

The middle panel is the paper's argument, made with real data. Diao et al. (2018) counted how many layers of cells GFP reached in two genotypes. Both medians are 2 layers, and the means are 1.65 and 1.84. Drawing samples from those two sets of counts, MWW calls a significant difference 8% of the time at 10 a group and 48% at 100. It isn't wrong that the groups differ, but it is wrong if the question is whether the median moved. The bootstrap never goes above 2.5%.

## Whole numbers break the bootstrap

The simulations in the paper drew from normal and beta distributions, which give decimals, and two samples of decimals almost never share a median. Two samples of whole numbers often do.

When the two sample medians are equal, `medianBootstrap` returns p = 1, whatever the rest of the data look like. For one experiment that is fair: a difference of zero is no evidence of a difference. However, drawing both groups from the same set of cell counts, it happens in 13% of experiments at 20 a group and 48% at 100, because both medians settle on the same whole number. One cell apart isn't enough either: at 100 a group, no experiment with medians within a cell of each other gave a p-value below 0.3.

Thus, a test that should give a false positive 5% of the time gives one 1.3% of the time at 20 a group and 0.5% at 100 (left panel). The paper recommends at least 10 samples a group. On counts, more samples make it worse.[^round]

## A cautious test misses real differences

The right panel is the cost. Diao et al.'s cell counts have a median of 5 in the wild type and 8 in the mutant. Drawing 20 a group from them, the bootstrap finds the difference 19% of the time and MWW 33%. At 100 a group, it is 60% against 93%.

A cautious test doesn't invent findings, though. Across every simulation with nothing to find, the bootstrap's false positives never passed 4.0%, so nothing here casts doubt on a result it called significant. It's the "no difference" results that deserve a second look.

Claude also tried Mood's median test, which counts how many values in each group sit above the median of both groups pooled. It keeps most of MWW's power (89%), but where the shapes differ its false positives drift up to between 7% and 10% at 100 a group: a milder case of the MWW problem. So there's no drop-in replacement.

## Closing

The title needs a caveat. On count data the bootstrap is safer than MWW and weaker, and which matters more depends on whether you'd rather miss an effect or claim one that isn't there. The lesson I take is an old one: simulate from data that look like yours. We simulated from smooth curves and then used the test on whole numbers.

The code and every number above are in [this blog's repo](https://github.com/mgjohnston/mgjohnston.github.io/tree/master/_bench/bootstrap-replication), if you'd like to check Claude's working (or mine!).

[^code]: Each point is 4,000 simulated experiments with 1,000 resamples each, so a 5% rate is good to about ±0.35 points. The samples are drawn from the published counts of [Cheval et al. (2020)](/LYMLYKPNAS/) and Diao et al. (2018), the datasets in the paper's Fig. 1. Claude's C versions of MWW and Mood's test agree with scipy to twelve decimal places, and its bootstrap is a line-for-line copy of the R function. The one-cell-apart figure is from a separate run of 2,500 experiments.
[^round]: To check it was the whole numbers, Claude drew both groups from a normal distribution (mean 10, standard deviation 3) and ran the test twice: on the decimals, and on the same draws rounded to whole numbers. The decimals gave about 4% false positives at every size from 10 to 100 a group. Rounded, it was 2.2% at 10 a group and 0.2% at 100.
