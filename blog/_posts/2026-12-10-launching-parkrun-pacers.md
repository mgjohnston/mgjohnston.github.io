---
layout: post
title: "Launching parkrun pacers: Facebook, Reddit and WhatsApp"
date: 2026-12-10 12:20:00 +0000
categories: [running]
tags: [parkrun, analytics, reddit, facebook, launch]
---
*Lessons from launching my first personal microsite: I shared [parkrun pacers](https://parkrun-pacers.matthew-johnston.com/?utm_source=blog) on Reddit and Facebook on Tuesday, about a thousand people came, and Reddit banned me for two hours.*

<div class="tldr" markdown="1">
**TL;DR**

- I shared the site on Tuesday 8 December. By Thursday morning it had about 1,050 visitors and 4,500 page views.
- Facebook sent 365 of those visitors and Reddit 158. Half arrived with no referrer at all.
- My r/parkrun post was viewed 15,000 times, a click-through rate of about 1%.
- Three posts linking to the same site was too much for a new account, and Reddit banned my whole account for two hours.
- Just over half of visits left after one page. Most of the rest looked up their own parkrun, and only 8% opened the insights.
- Crawlers fetched three times as many pages as people did.
</div>

<p class="series"><a href="/parkrun-pacers-run-a-little-fast/">pacer statistics</a> · <a href="/how-parkrun-pacers-is-built/">pacer build</a> · pacer launch</p>

## Counting without cookies

The site has no analytics script and sets no cookies. The numbers here come from the access log of Caddy, through a tool in my platform's MCP. I built that tool after the launch, to be able to quiz AI on visits without SSHing into the VM. Pleasingly, the log went back to midnight on launch day.

A visitor is an address and browser that was served a page. Crawlers and link previews are counted separately. The figures run to 10 am on Thursday 10 December.

## Tuesday

I built the site really for my own interest and fun. On Monday, I shared it with a few parkrunning friends on WhatsApp.

![Visitors an hour over the first two days: a Reddit spike from 10 am on Tuesday and a larger Facebook one that evening]({{ site.baseurl }}/images/parkrun-pacers-launch-traffic.png)

At the suggestion of one of them, I posted to r/parkrun at about 10 am on Tuesday and cross-posted it to r/UKRunners. From nothing, the site had 77 visitors between 10 and 11 am and 81 in the hour after.

By Thursday evening the r/parkrun post had 15,000 views, 45 comments and 19 upvotes (77% of the votes were up, so not everyone was keen). 83% of the views were from the UK. The r/UKRunners cross-post got no traction, at all.

My log has 158 visitors from Reddit, so that's a click-through rate of about 1%.

At 6 pm, I posted a new post of the early and late chart to r/dataisbeautiful. Three posts linking to the same site turned out to be too much for a new account: all three were "removed by Reddit's filters" and my whole account was banned for two hours. You can see it in Reddit's own chart for the r/parkrun post.

![Reddit's hourly views of the r/parkrun post: 1,000 to 2,000 an hour through Tuesday, nothing for two hours that evening, then back to 1,000]({{ site.baseurl }}/images/parkrun-pacers-reddit-views.png)

I also dropped it into a few parkrun groups on Facebook early that evening. Most of Facebook's 365 visitors arrived from 5 pm onwards, and the busiest hour of the two days was 6 to 7 pm, with 104 visitors and 427 page views.

| | Visitors | Share |
|---|---|---|
| Facebook | 365 | 34% |
| Reddit (site and app) | 158 | 15% |
| Search engines | 8 | 1% |
| No referrer | 524 | 50% |

Half of the visitors arrived with no referrer at all.[^noref]

## What people did

Just over half of the 1,221 visits left after one page. The rest stayed: a third of all visits went four pages or deeper, and 8% went ten or more.

What they did was look up their own parkrun. The most common journey by a long way was the home page, the list of events, an event, and then a particular Saturday there. About a quarter of visits saw an event's day and about a fifth saw a pacer's page.

So, on Wednesday I wrote the first JavaScript for the site (see [the build post](/how-parkrun-pacers-is-built/)) for exactly that journey:

- An event can be starred as "My parkrun". The phone remembers it and the home page offers it as a way back. Nothing is sent to the server.
- Events and pacers have a Share button that opens the phone's own share sheet.

There's also a new page for [where pacers are likely next](https://parkrun-pacers.matthew-johnston.com/pacing?utm_source=blog), derived from each event's past Saturdays.

Both a Facebook comment and the journeys made me change the "Ranking" page to a "Pacers" page. The only difference is the ordering, which is now by number of pacing events and PBs made. The original ranking was perhaps ambiguous that it was about pacers, and didn't celebrate volunteers in the way I wanted. The new way does, and it's now the most popular journey, as I expected.

The insights page, the subject of the whole [first post](/parkrun-pacers-run-a-little-fast/), was not popular at all – and only seen by 8% of visits.

## Crawlers

People viewed about 4,500 pages. Crawlers and link previews fetched 13,269, three times as many, in the same time.

The cool part is that most of them say what they are, so the log can tell a crawler from a link preview. 12,760 of the fetches were crawling, nearly all of it before 1 pm on Tuesday. The rest were previews: Facebook fetched one 259 times and WhatsApp 48 times (Slack and Teams announce themselves the same way). A preview is only fetched when someone pastes the link somewhere, so that's sharing I'd otherwise never see.

Not everything says what it is, though. At 1 am on Thursday 265 "visitors" turned up in a single hour, each from a different address and each loading exactly one page.

I'm naively surprised by the level of crawling, despite it being discussed often at events and on Hacker News. The site is very lightweight, so it's no issue. But many of the bots have no respect for robots.txt either, which is a little sad.

## Closing

I'd spent some time optimising the site for speed and size, so I didn't consider the number of people. I'm pleasantly surprised it took so much interest, and that the £20-a-year VM coped. As an added bonus, I got a new MCP tool out of it. Hopefully, people continue to have fun with it in the future!

[^noref]: Some of these will be people typing the address or coming back later, but a lot is probably apps that don't say where a click came from. So, I added a Share button whose links end `?utm_source=share`, which the log can count.
