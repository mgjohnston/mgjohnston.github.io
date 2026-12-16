---
layout: post
title: "Visualising data science: a view for every model, now that front ends are cheap"
categories: [ai, data]
tags: [machine-learning, xgboost, shap, maps, visualisation, open-data, jollyes]
series: ai-in-production
series_label: "Visualising Models"
---
*A map shows you things a table of postcodes can't. AI tools now let us build front ends that explain model decisions for everything we do.*

<div class="tldr" markdown="1">
**TL;DR**

- Looking at data shows you something tables don't, especially on a map. Do we really think shoppers from *Royal* Tunbridge Wells will flow to Tonbridge? You don't see that from postcodes.
- We never used to build these views, because a front end for one analysis was a lot of work. With Claude it's one prompt, so we now do it for every model.
- That lets us demo an idea and its outcome very quickly, see which data is pulling the model and why, or see it through the customer's eyes.
- The Jollyes views can't go on a blog, so there's a dummy to click on below: coffee shops across 35,672 English neighbourhoods. Looking at it showed me four things the scores didn't.
</div>

{% include series.html %}

I like exploring data by looking at it. My team are very used to me hand-drawing diagrams and schemas. I think a picture shows you something that tables don't, especially on geospatial datasets. Do we really think shoppers from *Royal* Tunbridge Wells will flow to Tonbridge? You don't see that from a list of postcodes.

## From a score per site to a map

Our new-store property model at Jollyes was the first use case. It predicts revenue for a proposed site from footfall, catchment and competition features (the footfall score is the one from the [embeddings post](/embeddings-llm-best-kept-secret/)). For a long time its output was a number per site: the property team got a spreadsheet that said *Bedford: 0.81*.

Then we moved to a more geospatial model, so spending the effort on building a map felt worthwhile to see the results. At the same time, I got Claude to build diagnostic maps for every leave-one-store-out (LOSO) run, where each store is predicted as if it weren't in the training data. Click a location and you see the catchment the model has drawn around it, where it thinks the customers come from, and which features are pushing the prediction up or down.

The first thing I did was look up my childhood home. Looking at where we think revenue will flow is still (for now) an intuitive human exercise. I knew from experience that the Cannon Lane ring road is not one to be taken lightly. Moreover, no one is going to drive across from High Brooms to the Tonbridge retail park. The road is big on the map, but it's congested, and they would all shop in Tunbridge Wells. Seeing this allowed us to rapidly build and test new push and pull features.

## We now do it for every model

A bespoke, interactive view of one model was a lot of front-end work for a one-off analysis, and often outside the data science skill set, so we shipped the number.

Front ends and UI have become cheap, and so we now build one for every model. It gives us three things:

- **We can demo an idea and its outcome very quickly**, before anyone has committed to building it properly.
- **We can see which data is pulling the model, and why.** When a ranging decision looks odd, we pull up the factors that drove it.
- **We can see it through the customer's eyes**, as with Jollyes Unwrapped.

It has reached my side projects too: the racing cars in an upcoming post have a live panel showing which inputs the network is attending to.

## A dummy example you can click on

None of the Jollyes views can go on a blog, so here's a toy built entirely from open data. An XGBoost model predicts how many coffee shops each neighbourhood in England should support. (A neighbourhood here is an LSOA, a census area of roughly 1,500 people.) The inputs are census features and a footfall proxy built from non-food commercial premises. The target is the real count of coffee shops on the food-hygiene register.

"Opportunity" is what the model expects minus what's actually there.

The model is tested on local authorities it wasn't trained on, so the same town is never in both train and test. Its mean absolute error is 0.64 coffee shops, against 1.05 for a naive guess. That's about 39% better, which is unremarkable.

Click any neighbourhood and the panel shows which data is pulling its prediction, as a SHAP waterfall: what each feature added or took away. For example, *high-street footfall +0.52, students +0.2, retired -0.3*. It's there for all 35,672 areas.

<div class="bleed">
<iframe src="https://coffee.matthew-johnston.com" title="Coffee shop opportunity map: click a neighbourhood to see the model's reasoning" loading="lazy" style="display:block;width:100%;height:82vh;border:0;background:#eee"></iframe>
</div>

(Full screen at [coffee.matthew-johnston.com](https://coffee.matthew-johnston.com). It's static files, so it runs on the [same VM](/mcps-turbocharge-ai-driven-development/) as everything else.)

## Four things I only saw by looking at it

Two of these were on the map, and two were in the panel of what was pulling the model.

1. **On the map, the countryside lit up.** Rural areas have low demand but even lower supply, so "demand minus supply" made empty fields look like prime coffee territory. Opportunity now only counts where the model predicts real demand.
2. **On the map, one neighbourhood had 1,079 coffee shops.** It's a chain registering every outlet to its head-office postcode. About 11 of these are now excluded from training.
3. **In the panel, one feature was doing all the pulling.** "Commercial activity" correlated 0.98 with the café count, because it was partly counting the cafés. I rebuilt it from non-food premises only.
4. **In the panel, the "special" data was barely pulling at all.** I was certain that household spending data (the Living Costs and Food Survey) would beat census proxies. It ranked 17th of 29 features, and the census columns I already had could reconstruct it with an R² of 0.99.[^lcf]

I found all four by looking, and a spreadsheet of scores would have shipped every one of them.

## Closing

What your model is doing, and why, is often much easier to understand visually, and you can spot errors you would have missed. AI has made this cheap!

It's also really fun. Data is fascinating, and always much more fun visualised.

The coffee model is only a dummy, but do [have a click around](https://coffee.matthew-johnston.com) and see whether you agree with it where you grew up!

[^lcf]: The survey isn't worthless. It's the only input in pounds, which matters for a revenue question rather than a count question. But it records where households live, not where they spend.
