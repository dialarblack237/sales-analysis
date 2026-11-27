# Findings

> **Synthetic data (seed 42).** The dataset comes from `salesanalysis/data.py`, which builds in growth, seasonality, a weekday effect, a regional mix, online growth and a discount effect. The analysis recovers those assumptions. These are not market facts about Cameroon.

## Dataset

- 12,635 orders from 2024-01-01 to 2025-12-31
- Total revenue 249.2 M XAF; average order value 19,720 XAF
- Revenue by year: 2024: 115.7 M XAF, 2025: 133.5 M XAF (latest year-over-year change +15.4%)

## Findings

1. **Seasonality.** December is the strongest month (index 1.59 vs. an average month of 1.00); February is the weakest (0.79).
2. **Category mix.** Groceries brings 43.5% of revenue.
3. **Concentration.** Rice 25kg alone is 27.8% of revenue; the top 3 products are 56.4%; 7 of 16 products make up 80%.
4. **Regions.** Douala and Yaoundé together account for 59.5% of revenue (Douala alone 31.3%).
5. **Weekdays.** Sat is the best day (index 1.44), Sun the weakest (0.72).
6. **Channels.** Online share of revenue rose from 13.1% in 2024Q1 to 28.1% in 2025Q4.
7. **Discounts.** 29.6% of orders carry a discount, giving up 3.0% of list-price revenue. Among Retail orders, discounted ones average 3.24 units versus 2.22 at full price.
8. **Wholesale.** Wholesale is 5.1% of orders but 25.6% of revenue.

## Caveats

- The discount comparison is observational; in this synthetic data it exists because the generator adds units to discounted orders.
- Weekday and monthly indices average over only two years.
- Revenue is net of discount, in XAF; there are no costs or margins in the data.
