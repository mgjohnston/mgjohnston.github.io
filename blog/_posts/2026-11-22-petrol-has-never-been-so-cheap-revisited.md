---
layout: post
title: "Petrol has never been so cheap (revisited)"
categories: [data]
tags: [petrol, inflation, python, claude]
image: /images/petrol26-fig1-2000-pounds.png
series: petrol
series_label: "2026"
---
*In 2020 I adjusted UK petrol prices for inflation and found that lockdown petrol was the cheapest since 2000. I've run it again with six more years of data. Even after the Ukraine war, petrol is "cheaper" than when I was in school.*

<div class="tldr" markdown="1">
**TL;DR**

- By the method of the 2020 post, petrol was cheaper than the lockdown low for 19 months in a row, from September 2024 to March 2026, when the war in the Middle East pushed prices back up.
- The week of 2 March 2026 was the cheapest week for petrol, after inflation, since weekly records began in 2003. On monthly figures February was the cheapest month since January 1992.
- The petrol wasn't what was cheap. Fuel duty has lost half its value since 2011. Had it kept up with inflation, a litre that week would have cost about 192p, not 132p.
- A week's average pay bought 568 litres in February, the most in records going back to 2000. An hour on the minimum wage bought 9.3 litres, nearly twice what it bought in 2000.
- New cars also go further on a litre. In the average new petrol car, a week's pay went about twice as many miles in February as it did in 2000.
</div>

{% include series.html %}

Six years ago, in the first lockdown, petrol was heading back towards £1 a litre and I [wondered how cheap that really was](/PetrolPrices/). I took the pump price, divided out inflation and found that in pounds of the year 2000, petrol had sat at around 70p a litre for two decades and had just dropped to 60p.[^data]

## The same chart, six years on

![Three panels. a: UK unleaded price per litre in January 2000 pounds, 2000 to December 2026; the May 2020 low of 60p is undercut from late 2024, reaching 54p in February 2026. b: the pump price as paid, not adjusted. c: the value of a pound since 2000, down to 39p by RPI and 49p by CPI]({{ site.baseurl }}/images/petrol26-fig1-2000-pounds.png)

Panel b is what the pump said, panel c is what a pound has been worth since January 2000, and panel a is one multiplied by the other. The lockdown low was 60p in year-2000 pounds. After it came 2022, when the invasion of Ukraine took petrol to 191.5p at the pump, which is 94p in those pounds, not far short of the 2012 peak of 97p.

And then it kept falling. By September 2024 the monthly price was back under the lockdown low, and it stayed there for 19 months in a row. February 2026 came in at 54p. At the pump that was 131p a litre, which doesn't sound like a record for anything, but between May 2020 and February 2026 prices in general rose by 40% on the index I used then,[^rpi] and petrol rose by 25%.

## It wasn't the petrol that was cheap

A litre at the pump is the fuel itself (crude oil, refining, delivery and the retailer's cut), fuel duty, and 20% VAT on both.

![Three panels. a: a litre of unleaded in January 2000 pounds since 2003, split into the pre-tax price, fuel duty and VAT; the duty band narrows steadily after 2011. b: the price in January 2000 pounds as it was and as it would have been with the tax of March 2011. c: the same two lines in pence as paid]({{ site.baseurl }}/images/petrol26-fig2-tax.png)

The blue part, the fuel, was not unusually cheap in March. It was 23p in January 2000 pounds. In the lockdown low it was 17p, and in the summer of 2003 it was 16p.

What has shrunk is, surprisingly, the tax (in grey). Fuel duty was set at 57.95p a litre in March 2011 and has not gone up since. It was cut by 5p in 2022 as a temporary measure, and the temporary rate has just been [extended again](https://www.gov.uk/government/publications/rates-and-allowances-excise-duty-hydrocarbon-oils), to June 2027. In January 2000 pounds the duty was 41p a litre in 2011 and is 21p now. Had it kept up with inflation (panels b and c), the litre that cost 132p in the first week of March would have cost about 192p.

## Litres per pay packet

Inflation is one yardstick. Pay is another, and they often aren't in lockstep. So I divided pay by the price of a litre, twice: once for a week of average earnings and once for an hour on the minimum wage.

![Four panels. a: litres of unleaded bought by one week of average UK pay, 2000 to 2026: 405 in January 2000, 325 in April 2012, 507 in May 2020 and a peak of 568 in February 2026. b: litres bought by one hour on the adult minimum wage: 4.8 in January 2000, 4.3 in April 2012, 8.3 in May 2020 and 9.3 in February 2026. c: miles per gallon of the average new petrol car on official tests: 35.9 in 2000, 53.1 in 2016 and 52.6 in 2020, dashed and flat after that. d: miles that a week of average pay goes in that car: 3,195 in January 2000, 3,505 in April 2012, 5,864 in May 2020 and 6,570 in February 2026, dashed after 2020]({{ site.baseurl }}/images/petrol26-fig4-litres-per-week.png)

A week's average pay bought 405 litres in January 2000, 507 in lockdown and 568 in February 2026, the most in the whole series. The minimum wage has moved further: an hour on it bought 4.8 litres in 2000 and 9.3 in February. Since 2000 petrol has gone up 1.7 times, average pay 2.4 times and the minimum wage 3.4 times.

A friend pointed out that a litre also goes further than it used to. On the official tests, the average new petrol car did 35.9 miles to the gallon in 2000 and 52.6 in 2020.[^mpg] That's panel c, and panel d uses it to turn the litres of panel a into miles. A week's average pay went about 3,200 miles in a new petrol car in January 2000 and about 6,570 in February 2026. That's 1.4 times the litres and twice the miles.

[^mpg]: The Department for Transport's table ENV0103 in its [fuel consumption tables](https://www.gov.uk/government/statistical-data-sets/env01-fuel-consumption): the average for new petrol cars registered in Great Britain each year, not counting hybrids. These are laboratory test figures, and cars use more fuel than that on the road. The table stops at 2020, so the dashed parts of panels c and d use the 2020 figure. It's also new cars only. The average car on the road is older and uses more.

[^data]: Weekly prices are from the Department for Energy Security and Net Zero's [weekly road fuel prices](https://www.gov.uk/government/statistics/weekly-road-fuel-prices), to the week of 7 December 2026. Inflation is published to October 2026, so Claude carried November and December forward at the latest annual rate (4.2% for RPI). Months before June 2003 are from the same department's monthly table, and pay is the ONS average weekly earnings series (total pay). The minimum wage is the adult main rate, which became the National Living Wage in 2016; the age it applies from has come down from 25 to 21 since.

[^rpi]: The Retail Prices Index, kept here so the charts match the old post. The ONS discourages its use because it overstates inflation. On the Consumer Prices Index, February 2026 was the cheapest month since March 1999 and fuel duty has lost 42% of its value. RPI is still the index that fuel duty is [meant to rise with](https://obr.uk/forecasts-in-depth/tax-by-tax-spend-by-spend/fuel-duties/) each year.
