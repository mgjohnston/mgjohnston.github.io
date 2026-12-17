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
- Mood's median test, which we left out of the paper, is more powerful (89%) and gives 4.4% when there is nothing to find. But with equal medians and different shapes it gives 7% to 10%, so it isn't a correct test of medians on counts either.
- On 424 comparisons from seven published datasets the three tests mostly agree. They part where the numbers are small: on single questionnaire answers the bootstrap found 1 difference where MWW found 30.
- Our test was the only one to stay at or under 5% in every case. "More conservative" is a fairer word for it than "superior".
</div>

During my PhD in the Faulkner lab, we measured how well plant cells are connected by making a single cell produce GFP, a fluorescent protein, and counting how many cells it had spread to through the [plasmodesmata](/WhyDoCellsCommuicate/). The counts are whole numbers, they are skewed, and their shape changes between treatments. Most studies compared them with the MWW test.

In [our letter to New Phytologist](/Bootstrap/), we pointed out that MWW asks whether two distributions are the same, not whether their medians are, and offered an R function, `medianBootstrap`, that tests the medians directly. A bootstrap resamples your own data, with replacement, thousands of times to see how far the difference in medians moves by chance.

Six years on, I asked Claude to reassess it. It rewrote the test in C and then did the one thing the paper didn't: it ran the simulations on counts.[^code]

## The warning about MWW holds

![Three panels of how often each test gives p below 0.05 as the samples in each group rise from 10 to 100. With no difference at all, MWW stays near 5%, Mood's median test rises from 1.8% to 4.4% and the median bootstrap falls from 1.6% to 0.5%. With the same median but different shapes, MWW rises from 8% to 48%, Mood's reaches 9.6% and the bootstrap stays near 2%. With a real difference in medians, MWW reaches 93%, Mood's 89% and the bootstrap 60%]({{ site.baseurl }}/images/bootstrap-revisited.png)

The middle panel is the paper's argument, made with real data. Diao et al. (2018) counted how many layers of cells GFP reached in two genotypes. Both medians are 2 layers, and the means are 1.65 and 1.84. Drawing samples from those two sets of counts, MWW calls a significant difference 8% of the time at 10 a group and 48% at 100. It isn't wrong that the groups differ, but it is wrong if the question is whether the median moved. The bootstrap never goes above 2.5%. (Most of that 48% turns out to be a shift too small for a median of whole numbers to show. With it removed MWW still gives 10%: see the aside further down.)

## Whole numbers break the bootstrap

The simulations in the paper drew from normal and beta distributions, which give decimals, and two samples of decimals almost never share a median. Two samples of whole numbers often do.

When the two sample medians are equal, `medianBootstrap` returns p = 1, whatever the rest of the data look like. For one experiment that is fair: a difference of zero is no evidence of a difference. However, drawing both groups from the same set of cell counts, it happens in 13% of experiments at 20 a group and 48% at 100, because both medians settle on the same whole number. One cell apart isn't enough either: at 100 a group, no experiment with medians within a cell of each other gave a p-value below 0.3.

Thus, a test that should give a false positive 5% of the time gives one 1.3% of the time at 20 a group and 0.5% at 100 (left panel). The paper recommends at least 10 samples a group. On counts, more samples make it worse.[^round]

## A cautious test misses real differences

The right panel is the cost. Diao et al.'s cell counts have a median of 5 in the wild type and 8 in the mutant. Drawing 20 a group from them, the bootstrap finds the difference 19% of the time and MWW 33%. At 100 a group, it is 60% against 93%.

A cautious test doesn't invent findings, though. Across every simulation with nothing to find, the bootstrap's false positives never passed 4.0%, so nothing here casts doubt on a result it called significant. It's the "no difference" results that deserve a second look.

## Mood's median test is more powerful, and also not quite right

Claude added a test we left out of the paper. Mood's median test counts how many values in each group sit above the median of both groups pooled, so unlike MWW it is aimed at the median.

| At 100 a group | Bootstrap | Mood's | MWW |
|---|---|---|---|
| Nothing to find | 0.5% | 4.4% | 5.2% |
| Same median, different shape (cell counts) | 3.5% | 7.4% | 6.6% |
| Same median, five times the variance (simulated counts) | 1.8% | 7.6% | 6.6% |
| Same median, different shape (layer counts) | 2.1% | 9.6% | 47.6% |
| A real difference in medians | 60% | 89% | 93% |

The first four rows should read 5%, and the last should be high.

Mood's is right where ours is wrong. With nothing to find it gives 4.4%, and from 30 a group upwards it finds more real differences than the bootstrap. At 100 a group it finds nearly as many as MWW. So the power our test gives up isn't the price of testing medians.

However, Mood's isn't a correct test of medians on counts either. With equal medians and different shapes it gives 7% to 10%, and in two of those three rows it is no better than MWW. The reason is whole numbers again. Both layer medians are 2, but 12% of the wild type's sites spread further than 2 layers and 15% of the mutant's, and the share above the median is what Mood's compares.

<details markdown="1">
<summary><strong>Aside: the same five rows as decimals</strong></summary>

To see how much of this is down to whole numbers, Claude ran the five rows again as decimals. Every count had up to half a unit added or taken away at random, so 7 cells becomes anything from 6.5 to 7.5. That keeps each group's shape and removes the ties. In the four rows with nothing to find, the second group was then shifted until the two medians matched exactly.

| At 100 a group, as decimals | Bootstrap | Mood's | MWW |
|---|---|---|---|
| Nothing to find | 3.4% | 3.6% | 4.6% |
| Same median, different shape (cell counts) | 4.2% | 4.4% | 7.2% |
| Same median, five times the variance (simulated) | 4.8% | 4.5% | 6.2% |
| Same median, different shape (layer counts) | 4.5% | 3.8% | 9.7% |
| A real difference in medians | 80% | 89% | 95% |

On decimals the paper is right. The bootstrap and Mood's both stay under 5% in every row, MWW still drifts up to between 6% and 10% where the shapes differ, and the bootstrap finds 80% of the real differences, not 60%.

The layer row needs a caveat, though. As counts, both medians are 2. Smoothed, they are 1.56 and 1.82: a quarter of a layer that a median of whole numbers can't show. Most of MWW's 48% on the layer counts is that shift, since with it removed MWW gives 10%.

</details>

So none of the three is a clean test of "the medians are equal" on counts. MWW asks whether one group tends to be larger, Mood's asks whether the same share of each group sits above a pooled median, and ours asks about a difference in medians that can only move in half cells.

## On real data the tests agree until the numbers get small

Simulations show what a test could do. To see what the three did on real experiments, Claude sent five subagents through papers that cite ours, looking for raw data deposited with them. Most deposit none. Seven do, and Claude ran all three tests on every pair of groups in them: 424 comparisons.[^census]

| Data | Comparisons | Sample medians equal | Bootstrap | Mood's | MWW |
|---|---|---|---|---|---|
| Cells showing GFP, four papers from the lab | 103 | 10 | 59 | 65 | 66 |
| Cells reached in an effector screen | 36 | 7 | 10 | 18 | 19 |
| Questionnaire answers | 195 | 140 | 2 | 34 | 39 |
| Hormone levels and test scores | 90 | 7 | 2 | 4 | 5 |

The last three columns count the comparisons with p below 0.05.

For the counts the lab usually collects, the choice of test rarely matters. The bootstrap and MWW land on the same side of 0.05 in 96 of the 103 comparisons, and in the two most recent papers all 34 agree. The effects there are mostly large (chitin takes the wild type's median from 10 cells to 6), and any test finds that.

However, the tests part where the numbers are small. In one experiment of the effector screen the counts run from 0 to 13 cells, and the bootstrap finds 2 differences in 15 where Mood's and MWW each find 7. One pair has medians of 2 and 3 cells and means of 2.1 and 3.8: the bootstrap gives p = 0.60 and MWW 0.002. Questionnaire answers are the extreme case. On single questions the two sample medians were equal in 119 of 153 comparisons, where the bootstrap can only return p = 1, and it found 1 difference against MWW's 30.

Real data come with no answer key, so a disagreement doesn't say which test is right. The nearest thing to one is in the questionnaire study, where 25 variables were measured before the participants were randomly shown different messages, so the groups can only differ by chance. Over those 75 comparisons the bootstrap found 0 differences, and Mood's and MWW 1 each. In none of the 424 did the bootstrap find a difference that MWW missed.

## Closing

The title needs a caveat. On count data the bootstrap was the only one of the three tests to stay at or under 5% in every case, but it gets there by giving a tenth of the false positives it should at 100 a group, and it finds about a third fewer real differences than MWW. "More conservative" is a fairer word than "superior", and with Mood's test in the paper it would have read as a trade-off, not a win. The lesson I take is an old one: simulate from data that look like yours. We simulated from smooth curves and then used the test on whole numbers.

The code and every number above are in [this blog's repo](https://github.com/mgjohnston/mgjohnston.github.io/tree/master/_bench/bootstrap-replication), if you'd like to check Claude's working (or mine!).

[^code]: Each point is 4,000 simulated experiments with 1,000 resamples each, so a 5% rate is good to about ±0.35 points. The samples are drawn from the published counts of [Cheval et al. (2020)](/LYMLYKPNAS/) and Diao et al. (2018), the datasets in the paper's Fig. 1. Claude's C versions of MWW and Mood's test agree with scipy to twelve decimal places, and its bootstrap is a line-for-line copy of the R function. The one-cell-apart figure is from a separate run of 2,500 experiments.
[^round]: To check it was the whole numbers, Claude drew both groups from a normal distribution (mean 10, standard deviation 3) and ran the test twice: on the decimals, and on the same draws rounded to whole numbers. The decimals gave about 4% false positives at every size from 10 to 100 a group. Rounded, it was 2.2% at 10 a group and 0.2% at 100.
[^census]: The cell counts are from [Cheval et al. (2020)](https://doi.org/10.1073/pnas.1907799117), [Tee et al. (2023)](https://doi.org/10.1073/pnas.2216397120), [Tee et al. (2026)](https://doi.org/10.1038/s44319-026-00789-2) and a preprint, [Raven et al. (2025)](https://doi.org/10.1101/2025.10.11.681807). The effector screen is the preprint of [Ohtsu et al.](https://doi.org/10.1101/2021.01.13.426415). The questionnaire data are from [More et al. (2023)](https://osf.io/z78hk/) and the hormone data from [Jang et al. (2024)](https://osf.io/uw6a7/). Comparisons within a dataset share control groups or participants, so they aren't independent. In the effector screen and the last two datasets the pairs compared were Claude's choice (each effector against free GFP, and every pair of groups), not necessarily the papers'.
