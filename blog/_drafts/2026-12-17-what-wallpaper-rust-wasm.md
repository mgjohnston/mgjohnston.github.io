---
layout: post
title: "What wallpaper is this? Image search in 267 kB of Rust, with no neural network"
categories: [ai]
tags: [rust, wasm, image-search, claude, side-projects]
image: /images/what-wallpaper-search.jpg
---
*I wanted to photograph a wallpaper and find out what it was, without sending the photo anywhere. The answer was a small Rust program that runs in the browser and on the server, and no image model at all.*

<div class="tldr" markdown="1">
**TL;DR**

- [What Wallpaper](https://wallpaper.matthew-johnston.com/?utm_source=blog) finds a wallpaper from a photo. You crop the pattern and it ranks 6,656 designs by colour, texture and pattern: 4,375 museum pieces and 2,257 that two retailers sell today.
- The photo never leaves the phone. Rust compiled to WebAssembly (WASM) turns the crop into 1,536 numbers in the browser, and only those numbers are sent.
- There is no neural network. The whole engine is 267 kB (106 kB compressed). The smallest image model Claude looked at was 11.8 MB.
- The same Rust builds the catalogue on the server and reads the photo in the browser, and a test checks that both give the same numbers, bit for bit.
- On made-up test photos it puts the right design first 90% of the time for an angled shot and 84% for a close-up. Making the catalogue 12 times bigger cost between 3 and 12 percentage points, depending on the kind of photo.
- What doesn't work: the test photos are made by computer and not taken in a room, the Finnish museums' picture host has refused my indexer every night for nearly ten weeks, and hardly anybody has visited.
</div>

**[TODO Matt: the moment that started this. Which wall was it, and where? And why did you ask for Rust and WASM by name? Two or three sentences. I've left the rest of this paragraph neutral.]** There are apps that will name a plant or a bird from a photo, and I wanted the same for wallpaper: point the phone at a wall, and find out what the pattern is and whether it is still for sale.

The brief I gave Claude on Saturday 10 October asked for a search that runs in the browser, keeps the photo on the device and works offline. It also asked for the core to be Rust compiled to WebAssembly (WASM), which lets a browser run compiled code at close to full speed. The first version was committed at 11:13 that night, and all 19 commits to date are Claude's.

![What Wallpaper showing the five closest designs to an angled photo of a 1750 floral wallpaper: five panels of the same paper from the Cooper Hewitt museum, each with a similarity of 0.99 and bars for colour, texture and structure]({{ site.baseurl }}/images/what-wallpaper-search.jpg)

The photo above is a museum picture of a wallpaper from 1750, tilted by a program as if taken from the side. The site compared it with 6,656 patterns in 35 ms. The museum holds several panels of that paper, and they are the top five.

## How it works

```
photo ──► crop the pattern ──► Rust in the browser (WASM)
                                     │  1,536 numbers, about 6 kB
                                     ▼  POST /api/search
                         API: the same Rust, built for Node
                                     │  compares with every pattern in memory
                                     ▼
                         ranked designs, each with a colour,
                         texture and structure score
                                     ▲
              every night: museum records and retailer feeds
              ──► fetch each new image ──► the same Rust ──► Postgres
```
{: data-alt="Diagram: a photo is cropped to the pattern, and Rust compiled to WASM in the browser turns the crop into 1,536 numbers, about 6 kB. They are posted to an API running the same Rust built for Node, which compares them with every pattern in memory and returns ranked designs, each with a colour, texture and structure score. Every night museum records and retailer feeds are read, each new image is fetched and put through the same Rust, and the result is stored in Postgres."}

It runs on [the same £20-a-year VM](/mcps-turbocharge-ai-driven-development/) as my other side projects: nginx, one small Node service and Postgres.

## A pattern as 256 numbers, with no neural network

The usual way to search by image is an embedding model such as CLIP. It turns a picture into a list of numbers, and pictures that look alike get lists that are close together. I've [written about embeddings before](/embeddings-llm-best-kept-secret/).

My brief asked for a baseline that could be measured before any expensive model, and Claude wrote down what a model would have cost. The image half of CLIP is 88.6 MB in its smallest form, and MobileCLIP, which is built for phones, is 11.8 MB.[^clip] Either would have to be downloaded before the first search. So the first version does without, and so does the site today.

Instead the Rust code counts three things about the crop, and the counts are the numbers:

- **Colour (114 numbers).** How much of the crop is each shade: 12 hues at three strengths and three brightnesses, plus six greys.
- **Texture (118 numbers).** For every pixel, which of its eight neighbours are brighter than it. The share of each arrangement says whether the surface is smooth, speckled or striped. This is a local binary pattern, a method from the 1990s, taken at two sizes.
- **Structure (24 numbers).** Which way the edges run, in 12 directions, also at two sizes. A stripe has one direction and a damask has all of them.

That makes 256 numbers for a picture. Two pictures are compared by how closely their lists point the same way, with colour counting for 45% of the score, texture 35% and structure 20%.

Two things help with a photo that isn't framed like the catalogue picture. Each catalogue image is stored twice, whole and as its middle half. And the photo is described six times: the whole crop and five smaller pieces of it. Six lists of 256 are the 1,536 numbers that leave the phone.

Because the three parts are kept separate, the site can show why a design matched (the three bars under each result), and "Pattern only, ignore colour" can set colour to nothing at search time.

The engine that does all of this is 267 kB, or 106 kB once compressed for the journey.[^sizes] That is more than 40 times smaller than the phone-sized model.

## The same Rust in the browser and on the server

A search like this has a way of going quietly wrong. If the catalogue is described by one program and the photo by another, the two can disagree in small ways, and a match that should score 1 scores a little less.

Here one Rust library does both. It's compiled three times: natively for the command line, to WASM for the browser, and to WASM again for the Node service. A test in each build checks a made-up image against a stored list of 256 numbers, and the lists must be equal exactly, not nearly.

Getting there needed one odd rule, which Claude wrote into the project's instructions: no trigonometry. To put an edge into one of 12 directions you would normally ask for its angle with an arctangent, and functions like that can differ in the last digit between one machine's maths library and another's. So the code never works out the angle. It compares the slope of the edge with five fixed numbers (the tangents of 15°, 30°, 45°, 60° and 75°), which only takes arithmetic that every machine does identically.

## The catalogue moved to a server after one day

Saturday's version sent the whole catalogue to the browser: 569 patterns, nearly all from museums, searched on the phone, with nothing sent anywhere.

On Sunday Claude researched retailers' product feeds. One wallpaper shop alone lists tens of thousands of designs, and at 25,000 the numbers by themselves come to 51 MB, to be downloaded again after every nightly price change. So the catalogue went behind a small API on Sunday evening.

That changed what I could promise. The site now says the photo never leaves your device, and that a numerical description of the crop is sent and not stored. The numbers are counts of colours and edges, and can't be turned back into the picture. The 569 patterns still ship with the site, so after one visit it works with no signal on that smaller catalogue.

The server's side of a search is small. It compares the photo with every one of the 6,656 patterns, twice each, with no clever index. That takes about 10 ms.

## Three museums and two retailers

The catalogue started with museum wallpaper, because museums publish it for anyone to use. Today that is 4,303 pieces from the Cooper Hewitt in New York, 45 from the Met and 27 from the Art Institute of Chicago.[^samples] They are lovely, and none of them is for sale.

For wallpaper you can buy I joined Awin, an affiliate network, where a retailer who approves you provides a file of their products that is refreshed daily. Two have approved so far, and their feeds have been read every night since November: Decorating Centre Online (1,962 designs on the site today) and House of Hackney (295). Those results show a price and a link, with a note that I may earn a commission. Ranking is by looks alone. **[TODO Matt: has Wallpaperdirect answered? It was pending on 11 October and isn't in the database. And has anyone clicked through?]**

Each night's run only redoes what has changed, and only a new picture is fetched and described. The three museum collections have been skipped as unchanged on 82 nights.

## How often does it find the right wallpaper?

To test it Claude took 120 of the museum pictures and spoiled each one in seven ways, to stand in for a real photo: a close-up of the middle, an angled shot, warm dim light, a piece of furniture in the corner, a blurry low-resolution copy, the repeat seen from further away, and a change of colour. The last was searched twice, once with colour ignored. With the unchanged pictures as a check, that makes 1,080 searches, and each is scored on whether the original came back first.

That test ran on Saturday's 569 patterns. The site now has 6,656, with far more to confuse a photo with, so for this post Claude ran the same 1,080 searches again, on the 569 and on the live site.[^bench]

Each row is 120 searches, and each number is how many of them did what the column says.

| Test photo | First, of 569 | First, of 6,656 | In the top five, of 6,656 |
|---|---|---|---|
| The same picture, unchanged | 120 | 118 | 120 |
| Warm, dim light | 119 | 115 | 119 |
| Seen from further away | 115 | 111 | 115 |
| Angled shot | 114 | 108 | 117 |
| Close-up of the middle | 108 | 101 | 109 |
| Blurry, low resolution | 99 | 85 | 100 |
| Furniture in the corner | 85 | 75 | 85 |
| Another colour, with colour ignored | 116 | 111 | 115 |
| Another colour | 11 | 6 | 11 |

![Dot chart of the share of test photos where the right design came back first, on the 569-pattern catalogue and on the live site's 6,656. The same picture unchanged: 100% and 98%. Warm, dim light: 99% and 96%. Seen from further away: 96% and 93%. Angled shot: 95% and 90%. Close-up of the middle: 90% and 84%. Blurry, low resolution: 83% and 71%. Furniture in the corner: 71% and 63%. Another colour with colour ignored: 97% and 93%. Another colour: 9% and 5%.]({{ site.baseurl }}/images/what-wallpaper-recall.png)

Every kind of photo did worse on the bigger catalogue, by between 3 and 12 percentage points. A clear photo from an angle still finds its wallpaper first 108 times in 120. A blurry one fell furthest, from 99 to 85. A photo with furniture across the corner was the weakest to begin with, and is now right 75 times.

Two of the unchanged pictures came second, which shouldn't happen, so Claude pulled up both. One lost to a second sample of the same frieze. The other is a plain brown paper, and it lost to another plain brown paper. The museum holds a lot of near-twins like these (the five panels in the screenshot above are the same paper), so some of the other misses will be the right wallpaper under a different catalogue number. I haven't counted how many.

A change of colour defeats it, which is by design: colour is 45% of the score, so the original came first 6 times in 120. With "pattern only" ticked it came first 111 times.

## What doesn't work

- **The test photos aren't photos.** They are catalogue pictures altered by a program, so the numbers above flatter it. Nobody has yet checked it on a set of real photos of real rooms, and that is the test that matters.
- **It sees colour and texture, not what is drawn.** A design with the same palette and the same busyness will score well whether it shows birds or flowers.
- **It can't find what isn't there.** Two retailers is a small part of what's for sale, so the closest match to your wall is usually only something like it. Above every set of results the site says these are "the nearest designs, not a guaranteed identification".
- **Finland has blocked me.** 3,000 wallpapers from Finnish museums are ready to add, but the host of their pictures answers my indexer with a "Just a moment..." page meant for robots. Every night since 11 October the run has given up after 28 refusals. Last week I was [counting other people's crawlers](/launching-parkrun-pacers/) on my site, and here mine is the one turned away.
- **Hardly anyone has come.** In the three days to 17 December the site had five visitors. **[TODO Matt: have you shared it anywhere yet?]**

## Closing

The engine is a few histograms from the 1990s, in a file smaller than most photos. For this job the old methods were small enough to send to a phone, and exact enough to test bit for bit.

**[TODO Matt: what you enjoyed, in your words.]** If you have a wallpaper you can't name, [try it](https://wallpaper.matthew-johnston.com/?utm_source=blog) and tell me what it finds!

[^clip]: Sizes of the image encoders as published for use in a browser, measured by Claude on 10 October: `clip-vit-base-patch32` at 88.6 MB with 8-bit weights (351.7 MB at full precision) and `mobileclip_s0` at 11.8 MB (45.5 MB). A model is still the plan for a second version, kept alongside this one.
[^sizes]: Measured on the live site on 17 December: the WASM file is 267,299 bytes and 105,554 gzipped. The rest of the app is 322 kB of JavaScript (117 kB gzipped) and 13 kB of CSS.
[^samples]: There are also 24 made-up sample patterns, labelled as samples, which were there to test prices and links before any retailer had approved.
[^bench]: The benchmark is part of the project. It makes its test photos from the museum's full-size pictures, which aren't kept in the repository, so for this run they were made from the 360-pixel thumbnails that are. That makes the 569 column up to 6 points lower than the figures from 10 October. The same 1,080 searches were then sent to the live site on 17 December, slowly, to stay under its limit of 60 searches a minute, and all of them were answered. Besides size there is one small difference between the two columns: before its second pass, over the smaller pieces of the crop, the 569 run keeps the best 96 candidates and the live site keeps 200. The server's part of a search took 10 ms at the median, and 95% were under 30 ms.
