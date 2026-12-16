---
layout: post
title: "Code golf for parkrun pacers: 21 million results, one round trip a page"
date: 2026-12-11 12:10:00 +0000
categories: [ai]
tags: [parkrun, flask, postgres, performance, claude, deployment]
series: parkrun-pacers
series_label: "build"
---
*My first round of code golf to maximise speed, minimise page size and optimise database storage.*

<div class="tldr" markdown="1">
**TL;DR**

- [parkrun pacers](https://parkrun-pacers.matthew-johnston.com/?utm_source=blog) is one Flask app and Postgres, on the same £20-a-year VM as my other side projects. I started in earnest on Sunday and it was public on Tuesday morning: 60 commits, nearly all written by Claude.
- 21.5 million results fit in 900 MB by packing each event day into one row of arrays. That's a quarter of the size of ordinary rows, though not for the reason Claude gave me.
- Every page is rendered on the server and kept until the data changes, which is once a week.
- A page is about 5 kB, small enough to arrive in a single round trip on dodgy parkrun signal.
- Crawlers and LLMs can read every page too, so they're only allowed on the five that name nobody.
</div>

{% include series.html %}

I paced at parkrun on Saturday morning, sketched a first version in my head that evening and started in earnest on Sunday. By Sunday evening it was deployed and scraping every UK parkrun, and on Tuesday at 10 am I shared it. Nearly all of the commits were written by Claude, in web Claude Code sessions, several running at once while I did something else.

Two things shaped the build. The server is a small VM (two cores and 4 GB of memory) shared with a dozen other projects. And the reader is somebody on their phone at a parkrun, with whatever signal the park has.

## 21.5 million results in under a gigabyte

To say whether a pacer had minutes in hand, or knew the course, I need their own running as well as their pacing. So the site stores every finisher at every event: 21.5 million results from just under 2 million people.

Claude's estimate for that as ordinary Postgres rows was about 90 bytes a finish, around 2 GB. I asked why it was so big compared to DuckDB ("That should compress down nicely").

The answer was that Postgres stores rows where DuckDB stores columns. Every row carries a 24-byte header, every finish needs two index entries, and "Postgres only compresses large values (TOAST), never small rows". TOAST is what Postgres does with a row too big for its 8 kB page: it compresses the largest values, then moves them out to a side table.

So Claude suggested making the rows big. Each event day is one row of arrays (athlete IDs, times, age groups, age grades), with the finishing position being the index into the array, for TOAST to compress. A GIN index on the athlete IDs finds the days one runner ran. It's an inverted index, keeping a list of days for each runner, and at 175 MB it's the one big index left: the primary key now has an entry per event day instead of per finish, and is 2.4 MB. The only cost, Claude said, was "query ergonomics": one runner's results need an `unnest`.

It worked, and the whole database is 900 MB. I wanted to see how, so I benchmarked it against ordinary rows, with 21 million dummy finishes in Docker.[^bench]

| | Ordinary rows | Packed arrays |
|---|---|---|
| Size, with indexes | 1,964 MB | 514 MB |
| Per finish | 93 bytes | 24 bytes |
| Read one event day | 0.5 ms | 0.5 ms |
| One runner's history | 0.4 ms | 5.5 ms |
| Every finish of 6,000 runners | 0.4 s | 10 s |

It is smaller, but not in the way I expected:

- **The size was right.** 93 bytes a finish against Claude's 90, and packed is a quarter of that.
- **The reason was wrong.** Almost nothing gets compressed (the athlete IDs on 2 of 85,838 event days), because Postgres's compressor gives up unless it saves a quarter. Compression saves 8% in all. The rest is the row header and primary-key entry that each finish no longer has.
- **It costs speed too.** One runner's history is 15 times slower, because every day they ran is unpacked in full to pick them out. At 5 ms a page doesn't notice. Pulling out every pacer's finishes took seconds, though, so those 1.35 million finishes now have a second table of ordinary rows.

All of that was on my laptop, with far more memory than the VM. Limited to the 768 MB the site is allowed, the ordinary rows no longer fit in memory. Reading an event day then takes 1.5 ms against 0.4 ms packed, four times slower, and one runner's history is only twice as slow packed (6.5 ms against 3 ms) rather than 15 times.

## Why server-side rendering

There were three ways to build the pages:

- **A web app (PWA).** The phone downloads a shell, then the JavaScript, then asks an API for the data. That's three or more round trips before there's anything to read, on the signal you get at a parkrun. A crawler or an LLM that doesn't run JavaScript sees an empty shell.
- **A static site (SSG).** Every page is built ahead of time. With 85,000 event days and 23,000 pacers that's over 100,000 pages to rebuild every week on two shared cores, and most of them nobody will open.
- **Server-side rendering (SSR).** The server builds a page as HTML when it's asked for, and the first response is the whole page.

We went with SSR: one plain Flask app and Postgres, with no framework in the browser.

```
my laptop at home: pacers scrape-all
      │  fetch a results page from parkrun
      │  parse it here
      ▼  POST /api/pages {event, date, rows}
Caddy ──► /api/*   ──► api: Flask
      └─► the rest ──► web: nginx ──► api.internal:8000
                                          │
                                          ▼
                                     Postgres 16
```
{: data-alt="Architecture diagram: the scraper on my laptop fetches a results page from parkrun, parses it and POSTs the rows to /api/pages. Caddy sends /api/ requests to the Flask api and everything else to nginx, which calls the api over the internal network. The api reads and writes Postgres 16."}

(The scraper runs on my laptop at home because parkrun refuses requests from hosting providers.)

SSR's weakness is that the server does the work on every request. Here it doesn't have to. The data changes once a week and nobody logs in, so a page is the same for every visitor. Each page is built the first time someone asks for it and kept until the data changes.

The slow part is the dataset behind the insights, which is the slow kind of query in the table above: 7 to 18 seconds to build. So when the data changes it's rebuilt in the background into a cache, while visitors carry on reading the old one.

## One round trip, about 5 kB

A server can send about 14 kB (ten packets) before it has to wait for the phone to acknowledge any of it, so a page under that arrives in a single round trip. Getting well under it became the game.

On Sunday evening the home page was 87 kB, which is about six seconds on a slow phone connection. Today it is 5.7 kB, and the insights page with its nine charts is 7.1 kB. What got it there:

- **Compression.** Brotli, at its best setting.
- **Only the CSS a page uses,** inline. A test checks that every class on a page has its rule on that page.
- **Charts without script.** Every chart is inline SVG built in Python, a few hundred bytes each.
- **50 rows at a time.** The long lists are paged.

There's no script, font or image to fetch afterwards.[^icon] The site's first JavaScript came after launch, for a Share button and a "My parkrun" star: a line each, inline.

## Crawlers only get the pages with no names

Being readable by link previews and LLMs is also a problem. Most of the pages are about named volunteers, and I didn't want a pacer's name and their seconds off target turning up in a search engine or a chatbot. So robots.txt opens only the five pages that name nobody, and a test checks that no pacer's name is on any of them. Not every crawler honours it, as [the launch post](/launching-parkrun-pacers/) found.

## Closing

It was a lot of fun to get every page into one round trip, with no fancy frameworks. I enjoyed learning SSR, meeting the traditional database trade-off of small against fast for myself, and picking up some new SQL on arrays (`unnest` and `@>`).

It's also been fun to watch 21 million results arrive on a £20 machine!

[^bench]: The scripts are in [this blog's repo](https://github.com/mgjohnston/mgjohnston.github.io/tree/master/_bench/parkrun-pacers). The dummy data is 21.1 million finishes over 86,000 event days, and its packed arrays come out at 14 bytes a finish, the same as the real table. Timings are one connection.
[^icon]: The one extra fetch is a 3 kB icon.
