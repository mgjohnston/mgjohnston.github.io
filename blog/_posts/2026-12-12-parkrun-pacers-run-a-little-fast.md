---
layout: post
title: "Parkrun pacers prefer to run a little fast"
date: 2026-12-12
categories: [running, data]
tags: [running, parkrun, statistics, data]
---
*I paced at parkrun for the first time on Saturday and came in four seconds early. To find out whether that was any good, I collected two years of results for every UK parkrun.*

<div class="tldr" markdown="1">
**TL;DR**

- I paced 32:00 at Coldham's Common on 5 December and ran 31:56. That’s pretty much bang average!
- Across 80,311 pacing runs in two years, just under two-thirds finished within 10 seconds of their target and the median run is 2 seconds early.
- Of the runs between 6 and 19 seconds out, 66% were early. Pacers would rather be a little under than a little over.
- Slower targets are harder to hit.
- Sadly, I probably won’t get better as practice, hills and crowds don’t affect the average.
</div>

<p class="series">pacer statistics · <a href="/how-parkrun-pacers-is-built/">pacer build</a> · <a href="/launching-parkrun-pacers/">pacer launch</a></p>

I was solo this week at parkrun and my legs were tired from a mid-week run, so I was going to trot round before [Mill Road Fair](https://www.millroadwinterfair.org/). As I arrived, I saw it was a pacing week with some bibs left over, I chose an easy 32 for my first attempt – believing having a few minutes in hand (a new favourite Claudism) would make my pacing better – over my other option of 29.

I was pleased with my result: four seconds early; and then wondered was that any good? parkrun publishes every result, and lists that week's volunteers with their roles, so you can see who paced and what they ran (very important for the parkrun awards!). So, I built [parkrun pacers](https://parkrun-pacers.matthew-johnston.com/?utm_source=blog) over the next few days.[^series]

## Working out the target and results

Parkrun doesn't publish the time each pacer was aiming for, so the site works it out from the finish, to the nearest minute. My 31:56 is taken to be a 32:00 pacer who was 4 seconds early.

Naturally then, a 25-minute pacer who finishes in 25:40 reads as a 26-minute pacer who was 20 seconds early. So, no run can show as more than 30 seconds out.

I scraped two years of results from 906 UK parkruns[^slowly]: about 85,000 event days and 21.5 million finishes, of which 80,311 are pacing runs by 23,443 pacers.[^once]
Last Saturday alone, 1,229 people paced at 153 events, and for 156 of them it was the first time in those two years (including me!). 17,977 finishers came home in the minute under a pacer's time, and 2,406 of those set a new PB.[^tocheck] I’ve tried to build the site around celebrating the volunteers by giving awards for pacing achievements and counting how many PBs they’ve helped create.

## A little early

![Where 80,311 pacing runs finished against their target: 59% early, 35% late]({{ site.baseurl }}/images/parkrun-pacers-early-late.png)

The median pacing run is 2 seconds early, and 4,713 runs (about 6%) were exactly on the second.

To check, I only counted runs between 6 and 19 seconds off the pace: any closer is as good as on time, and a run 20 seconds or more out could belong to the next minute along. That leaves 34,140 runs: 22,561 early and 11,579 late, so 66% early. With no preference you'd expect an even split, and a chi-squared test puts the chance of one this lopsided at well under one in a million (χ² = 3,533).[^chi]

## Slower targets are harder

| Target (minutes) | Runs | Median miss | Within 10 s |
|---|---|---|---|
| 22 or faster | 10,348 | 6 s | 71% |
| 23 to 26 | 20,852 | 6 s | 69% |
| 27 to 30 | 22,449 | 7 s | 65% |
| 31 to 35 | 17,122 | 8 s | 58% |
| 36 or slower | 9,540 | 11 s | 48% |

A 22-minute pacer lands within 10 seconds 71% of the time. A 36-minute pacer manages it less than half the time.
However, the slower pacers aren't any worse at it. As a share of the time run, the median miss is the same at both ends (0.45% against 0.46%).

## What helps a pacer

![Share of pacing runs within 10 seconds of target, by target time, time in hand, runs at that event and parkruns anywhere in the year before]({{ site.baseurl }}/images/parkrun-pacers-what-helps.png)

- **Time in hand.** This was my original guess of pacing 32 over 29, and it doesn’t make a huge difference (unless you’re really on the wire: 56% of pacers are within 10 seconds with under a minute to spare, 63% with one to three minutes, and 68% with eight or more).[^inhand]
- **Knowing the course.** 55% for a pacer new to the event, and 67% for one who ran there 31 times or more in the year before. It still holds after allowing for how often they run anywhere.
- **Running often.** 53% for pacers with fewer than 10 parkruns in the year before, and 66% for those with 40 or more. This one isn't adjusted for knowing the course, so the two overlap.

## What doesn't

Practice! Across everyone, first-timers land within 10 seconds 57% of the time and pacers on their 11th go or later 71%, which looks a lot like practice.

![Within 10 seconds of target by how many times the pacer had paced before: all runs rise from 57% to 71%, but each pacer against their own other runs stays flat at about 65%]({{ site.baseurl }}/images/parkrun-pacers-practice.png)

Follow the same pacer from one run to the next, though, and it's flat: 63% the first time and 65% ever after. The good ones were good from the start, and the ones who weren't mostly don't come back.

These don't seem to matter either:

- **Being a steady runner.** 63% for pacers whose own times barely change from week to week, and 64% for the most erratic.
- **Crowds.** 60% at events with under 150 finishers and 66% at those with 500 or more. If anything bigger fields are easier, but not by enough to count.
- **Hills.** 65% at the flattest events and 63% at the hilliest. (My hill figure is the ground within 700 m of the start rather than the course itself, so a flat promenade under a cliff counts as hilly.)

The working behind all of these is on the [insights page](https://parkrun-pacers.matthew-johnston.com/insights?utm_source=blog).

## Closing

I found pacing a really fun new challenge – instead of chasing a PB, I was focussed on hitting 6:22 mins/km (and then readjusting). Moreover, parkrun relies on volunteers, so do give it a go: you can [look here for the next paced event](https://parkrun-pacers.matthew-johnston.com/pacing?utm_source=blog). Also don’t forget they are all volunteers, and there’s many reasons to miss a time from helping along someone struggling for their PB to slipping in the mud.

If you’re a pacer [look yourself up](https://parkrun-pacers.matthew-johnston.com/?utm_source=blog) and drop me an email with any feedback!

[^series]: It's unofficial: not run, sponsored or endorsed by parkrun. The figures come from parkrun's public results pages.
[^slowly]: Parkrun asks you to scrape one page every 10 seconds so it’s been an excruciating wait.
[^once]: Nearly half of them (11,225, or 48%) paced just once in the two years. At the other end, 1,824 pacers (8%) paced ten times or more and ran 39% of all the pacing runs between them. The most is 93.
[^chi]: It comes out at one in 10<sup>769</sup>. That test treats every run as independent, though, and the same pacers and parkruns turn up again and again. Counting each pacer once (were they more often early or late?) it's 8,819 early to 5,021 late, about one in 10<sup>228</sup>. Counting each parkrun once, 430 had more early runs than late and 91 the other way round, about one in 10<sup>49</sup>. And on my Saturday alone, where nobody appears twice, 322 of 504 were early (64%), about one in two billion.
[^tocheck]: Is that more PBs than you'd expect by chance? Over the last twelve weeks, 14.4% of finishers in the minute under a pacer's time set a PB. Finishers in the same minutes with no pacer just ahead of them managed 13.6%. That's about 6% more PBs, or roughly 130 extra a week.
[^inhand]: Time in hand is the Claude term and I now can’t see a better one – the woes of AI. It is the pacer's best non-pacing time at that event in the two years before, against the time they paced.
