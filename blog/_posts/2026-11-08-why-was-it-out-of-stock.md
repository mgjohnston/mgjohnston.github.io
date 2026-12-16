---
layout: post
title: "Why was it out of stock? The same answer whether you click or ask Claude"
categories: [ai]
tags: [mcp, claude, retail, availability, data-science]
series: [ai-in-production, deterministic-mcp]
series_label: "out of stock"
---
*Asked why a shelf was empty, Claude would blame our distribution centre, which took a lot of assumptions. Our data science team built an availability tool where the answer comes from deterministic functions, and Claude just calls them.*

<div class="tldr" markdown="1">
**TL;DR**

- On our analyst MCP, Claude writes SQL for each question. Asked why a product was out of stock in a store, it used to check whether the distribution centre (DC) was out of stock too, and blame the DC if it was.
- That rested on assumptions that often didn't hold. There's a lag of two to five days between the DC and the store, so what the DC has today isn't what mattered. And two people asking the same question could get different numbers and different reasons.
- Our data science team built an availability tool that works it out in advance. It estimates the sales we missed on each day a shelf was empty, and gives every missed sale one cause from a fixed list.
- The web app and Claude call the same Python function over the same tables, so it's the same answer for everyone, every time, whether they click or ask.
- Deterministic tools like this let AI agents do complex tasks cheaply, quickly and correctly, and people can ask the question with a cheaper model.
</div>

{% include series.html %}

## Claude blamed the DC

On our [analyst MCP](/stateful-retail-analyst-mcp/), Claude writes SQL for each question, and that works well for most of what people ask.

"Why was this out of stock?" is a harder question. Claude would find the days the store had none, look at the DC, and if the DC was out of stock too, say the DC was the cause. It's a reasonable guess, and I'd probably have made it myself. But it rests on a lot of assumptions, and Claude rarely says it can't answer with the data available.

The biggest assumption is that today's DC stock is what matters. There's a lag of two to five days between the DC and the store, depending on the route and the day. The stock that should be on the shelf today was allocated to the store days ago. So, the DC being out of stock today often isn't why the store is. The DC could have had plenty when it mattered, with the delivery turning up late. Or it could have been empty then and full again now, and Claude would have found nothing wrong, depending on how it was prompted and which model was being used.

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
{: data-alt="Timeline, Monday to Friday. DC stock is 0, 0, 400, 400, 400 and the store shelf is 2, 0, 0, 0, 0. Monday's allocation run fills Thursday's lorry and the DC has none to send. The lorry arrives on Thursday with none on board. On Friday Claude looks at the DC and sees 400."}

The DC was empty on Monday and Tuesday and restocked on Wednesday. By Friday it looks fine, so the cause has gone from the place Claude was looking.

It also wasn't consistent. Claude wrote new SQL each time, so the answer varied by session and by how the question was worded. Two people asking the same thing could get different numbers and different reasons. A state-of-the-art model could make the leap, search back and make a better judgement. But that's expensive in tokens and time.

## What we built

We started by giving Claude better data. In early November we added purchase orders into the DC and into stores, so the flow from supplier to DC to store to customer could be followed. The next day we started on the tool. It went live on 24 November and we shared it with the business on 4 December, 38 commits later. Most of those commits refined the causes.

The tool answers two questions: how much did we miss, and why.

For how much, it forecasts what each product would have sold in each store on each day, from recent days of the same weekday when the shelf opened with stock. It only uses days with stock, so a run of empty days doesn't drag the forecast down to zero. Missed sales are the forecast less what sold, on days the shelf was empty or sold out.

For why, every missed unit gets one cause. The causes are checked in a fixed order, and each takes the units it explains and passes the rest on:

1. Stock loss: stock that left the shelf without a sale, such as write-offs.
2. Supply: the DC had none to send, or ran out before it got to this store.
3. Timing: the delivery was late, or reached the shelf late.
4. Allocation: the store wasn't sent enough, for example because the forecast was too low.
5. Demand: it sold more than usual.
6. Unknown: none of the above.

## How it handles the lag

For each missed day, the tool finds the allocation run that should have stocked the shelf for that day. That's the store's latest run whose delivery was due before the day. It reads what the DC had at that run, not what it has today. In the example above, it reads Monday's run, finds the DC had none to send, and Friday's missed sales come back as supply.

So, "the DC was empty" only comes back as the cause if the DC had nothing to send when this store's delivery was decided. If the DC had the stock and the store still ran out, the tool carries on down the list to timing, allocation and demand.

It also reads supply across the whole run of empty days. If a DC shortage started the outage and a later run went through fine, the shortage is still found.

## One function, two ways in

There are two ways to use the tool: an interactive web app, and Claude. Both call the same Python function over the same tables, which are rebuilt every Monday. The Claude route only trims the result so it's shorter to read.

We reused the pattern we had built for our deterministic pricing tool:

```text
BEFORE

         competitor prices
           /           \
    raw tables      cleaned prices,
    (prices,        elasticity,
     stock)         sales
        |               |
     Claude        pricing tool

Claude has no pricing science
and does its own thing

AFTER

         competitor prices
                |
       shared pricing core
    (all the pricing science)
           /         \
      MCP call     API call
         /             \
     Claude        pricing tool

Claude shares the same pricing science
```
{: data-alt="Before and after diagram. Before: Claude reads raw price and stock tables while the pricing tool reads cleaned prices, elasticity and sales, so Claude has no pricing science and does its own thing. After: one shared pricing core holds all the pricing science. Claude reaches it by MCP call and the pricing tool by API call, so both share the same pricing science."}

The availability tool is the third one built like this, after pricing and marketing.

Moving people and AI agents over to it was easy. We updated the MCP's `about()` context, which Claude reads at the start of every session, to teach models that this tool is the way to answer availability questions.

## When it's wrong

It's deterministic, which doesn't make it right every time. The reason won't be correct for every product in every store, so at launch we asked people to send in the ones that look wrong. Before, a wrong answer from Claude was gone with the chat. Now we fix the method once, for everyone.

## Closing

The original concept was partly inspired by my [sprite tools](/725-sprites-for-9p/), where `lint` already knows that a leg has to join the body. Here the tool already knows that today's DC stock is the wrong place to look.

Both follow a general principle we've uncovered: deterministic tools let AI agents do complex tasks cheaply, quickly and correctly. The more tooling the agents have, the more they can do. It also lets people use cheaper models, such as Sonnet, for these questions, as the model is no longer doing anything complex.[^adam]

[^adam]: Thanks to Adam Lissaman, who built it, along with the pricing and marketing tools.
