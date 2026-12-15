---
layout: post
title: "Why was it out of stock? The same answer whether you click or ask Claude"
categories: [ai]
tags: [mcp, claude, retail, availability, data-science]
---
*Claude kept blaming our distribution centre for empty shelves, and it was often wrong. Our data science team built an availability tool where the answer comes from one Python function, and Claude just calls it.*

<div class="tldr" markdown="1">
**TL;DR**

- On our analyst MCP, Claude writes SQL for each question. Asked why a product was out of stock in a store, it used to check whether the distribution centre (DC) was out of stock too, and blame the DC if it was.
- That was often wrong. There's a lag of two to five days between the DC and the store, so what the DC has today isn't what mattered. And two people asking the same question could get different numbers and different reasons.
- Adam Lissaman on our data science team built an availability tool that works it out in advance. It estimates the sales we missed on each day a shelf was empty, and gives every missed sale one cause from a fixed list.
- The web app and Claude call the same Python function over the same tables, so it's the same answer for everyone, every time, whether they click or ask.
- It has presets (last week, the last 4 or 13 weeks, by store, product or category), which save tokens and mistakes. Every answer comes with the date of its data, its assumptions and its warnings.
- In its first three weeks on Claude, 33 people used it.
</div>

## Claude blamed the DC

On our [analyst MCP](/stateful-retail-analyst-mcp/), Claude mostly writes SQL for each question. That works well when the question is a lookup: what did this store sell last week, which products are on promotion.

"Why was this out of stock?" isn't a lookup. Claude would find the days the store had none, look at the DC, and if the DC was out of stock too, say the DC was the cause. It's a reasonable guess, and I'd probably have made it myself.

But there's a lag of two to five days between the DC and the store, depending on the route and the day. The stock that should be on the shelf today was allocated to the store days ago. So, the DC being out of stock today often isn't why the store is. The DC could have had plenty when it mattered, with the delivery turning up late. Or it could have been empty then and full again now, and Claude would have found nothing wrong.

Here is that second case with made-up numbers. The shelf is empty from Tuesday, and on Friday somebody asks why.

```text
day             Mon   Tue   Wed   Thu   Fri
DC stock          0     0   400   400   400
store shelf       2     0     0     0     0
                  |                 |     |
                  |                 |     Claude looks at the DC
                  |                 |     today and sees 400
                  |                 |
                  |                 the lorry from Monday's run
                  |                 arrives with none on board
                  |
                  Monday's allocation run fills Thursday's
                  lorry, and the DC has none to send
```

The DC was empty on Monday and Tuesday and restocked on Wednesday. By Friday it looks fine, so the cause has gone from the place Claude was looking.

The data made it worse. Claude could only see stock as a weekly snapshot, plus today's allocation, and it couldn't see purchase orders or goods received at all. So, it was guessing a daily cause from a weekly picture.

It also wasn't consistent. Claude wrote new SQL each time, so the answer varied by session and by how the question was worded. Two people asking the same thing could get different numbers and different reasons.

## What Adam built

Adam started by giving Claude better data. In early November he added purchase orders into the DC and into stores, so the flow from supplier to DC to store to customer could be followed. The next day he started on the tool. It went live on 24 November and he shared it with the business on 4 December, 38 commits later. Most of those commits are him refining the causes.

Two days after it went live, a colleague asked me for something like it. I got to send a link and say that Adam had already built their ask.

The tool answers two questions: how much did we miss, and why.

For how much, it forecasts what each product would have sold in each store on each day, from recent days of the same weekday when the shelf opened with stock. It only uses days with stock, so a run of empty days doesn't drag the forecast down to zero. Missed sales are the forecast less what sold, on days the shelf was empty or sold out.

For why, every missed unit gets one cause. The causes are checked in a fixed order, and each takes the units it explains and passes the rest on:

1. Stock loss: stock that left the shelf without a sale, such as write-offs.
2. Supply: the DC had none to send, or ran out before it got to this store.
3. Timing: the delivery was late, or reached the shelf late.
4. Allocation: the store wasn't sent enough, for example because the forecast was too low.
5. Demand: it sold more than usual.
6. Unknown: none of the above.

With made-up numbers again, ten missed units might come out like this:

```text
10 units missed: one product, one store, one week

stock loss ##     2   written off after a count
supply     #####  5   the DC had none to send
timing     #      1   the delivery was a day late
allocation #      1   the store's forecast was too low
demand     #      1   it sold more than usual
unknown           0
```

The rows always add up to the units missed, so nothing is counted twice and nothing is left out.

## How it handles the lag

For each missed day, the tool finds the allocation run that should have stocked the shelf for that day. That's the store's latest run whose delivery was due before the day. It reads what the DC had at that run, not what it has today. In the example above, it reads Monday's run, finds the DC had none to send, and Friday's missed sales come back as supply.

So, "the DC was empty" only comes back as the cause if the DC had nothing to send when this store's delivery was decided. If the DC had the stock and the store still ran out, the tool carries on down the list to timing, allocation and demand.

It also reads supply across the whole run of empty days. If a DC shortage started the outage and a later run went through fine, the shortage is still found.

## One function, two ways in

There are two ways to use the tool: an interactive web app, and Claude. Both call the same Python function over the same tables, which are rebuilt every Monday. The Claude route only trims the result so it's shorter to read.

```text
  web app (click)        Claude (ask)
         |                    |
         |             MCP tool call
         |                    |
         +---------+----------+
                   |
          one Python function
                   |
    tables rebuilt every Monday:
    forecast, missed sales, causes
```

So, it's the same answer for everyone, every time, whether they click or ask. The tool's own description tells Claude to use it for these questions and not to write SQL, because SQL written on the spot won't reproduce the forecast or the causes. When Claude has used it, the answer says so, which is how people know they're looking at the data science team's numbers and not a fresh guess.

This is Adam's own before and after, adapted from the email he sent when it launched:

| | Before | Now |
|---|---|---|
| How much was lost | Out-of-stock days counted, not valued consistently | Revenue lost, estimated from what the product normally sells when it's in stock |
| Why it was lost | Claude's best guess from a few tables | One reason per lost sale |
| Source data | Weekly stock counts and today's allocation | Daily stock, every day's allocation, purchase orders and goods received |
| Data problems | Not visible to Claude | Removed or flagged, and every answer states its dates and caveats |
| Consistency | Answers varied by session and by wording | Always the same figures as the web app |

In its first three weeks, 33 people used it through Claude, making 624 calls.[^others] The busiest day was the Monday of the trade meeting, when 14 people used it.

![Bar chart of the number of people using the availability tool through Claude each day from 26 November to 15 December 2026. Between 1 and 7 people a day in the first week, 9 on the day of the launch email on 4 December, a peak of 14 on Monday 7 December, and 11 on Monday 14 December. Weekend days are mostly 1]({{ site.baseurl }}/images/availability-tool-people-per-day.png)

It got into the weekly routine quickly. Three days after Adam's launch email, the Monday trade meeting deck had a slide on lost sales that gave its source as the "Data Science availability model". The notes from our daily trade call now track the top ten products by missed sales, and when each one is due back.

## Presets and caveats

Claude doesn't write any date logic. It picks a period (last week, the last 4 weeks or the last 13) and a scope (everything, a store, a product, or a product in one store). It can rank stores, products, categories or departments by what they missed. Each result suggests the next call, so going from the whole estate down to one product in one store is a few calls, each a short list of arguments. That saves tokens and mistakes.

Every answer also carries the date of its data, its assumptions, its warnings, and a list of what it doesn't model. The warnings are where a lot of the domain knowledge lives. For example, a week with a stocktake shows a jump in stock loss. The count found that loss, but it didn't happen that week, so the tool flags the week and Claude doesn't report it as things getting worse.

The tool also tells Claude what not to do. It mustn't guess how many customers bought something else when their product was missing. It can offer to check.

## What it doesn't do

It's deterministic, which doesn't make it right every time. Adam said so when he launched it: the reason won't be correct for every product in every store, and he asked people to send him the ones that look wrong.

It only covers completed weeks, so it can't tell you what the DC has right now. It can say the DC was short, but not why the supplier was. Adam has started a list of known supplier problems for it to read, which is a proof of concept for now. It doesn't count a customer who bought a substitute. And a product that shows as in stock on the system, with an empty shelf, isn't a missed sale until a stock count corrects it.

The difference is where a wrong answer gets fixed. Before, a wrong answer from Claude was gone with the chat. Now it's a line in the method that Adam can change once, for everyone.

## Closing

Claude writing SQL is fine when the question is a lookup. When the answer depends on how the business runs, like the lag between the DC and the store, I'd now put that in code once. Then everyone gets it, including Claude.

It's the same idea as my [sprite tools](/725-sprites-for-9p/), where `lint` already knows that a leg has to join the body. Here the tool already knows that today's DC stock is the wrong place to look.[^adam]

[^others]: The pricing and marketing tools are built the same way. Over the last 30 days, 13 people used the pricing tool and 19 the marketing tool through Claude.
[^adam]: Thanks to Adam Lissaman, who built it, along with the pricing and marketing tools.
