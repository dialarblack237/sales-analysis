# Methodology

## Why synthetic data
No real sales data was available, and publishing a real shop's numbers would not be appropriate. `salesanalysis/data.py` therefore generates orders with a seeded random generator (`numpy.random.default_rng(seed)`), so every run with the same seed gives the same file.

## What the generator builds in
| Effect | How it is built in |
|---|---|
| Growth | order volume rises 18% per year |
| Seasonality | +25% orders in December, +15% in August and September |
| Weekday effect | per-weekday multipliers (Saturday highest, Sunday lowest) |
| Regional mix | fixed weights, Douala and Yaoundé largest |
| Online growth | online probability rises from 10% to 30% over the period |
| Segments | Retail 80%, Business 15%, Wholesale 5%, with larger quantities for the last two |
| Discounts | 30% of orders get 5, 10 or 15% off, and discounted orders get slightly more units |

The analysis then tries to recover these effects. That shows the code works; it says nothing about real markets.

## Analysis choices
- **Revenue** is net of discount, in XAF.
- **Seasonality index**: mean revenue of each calendar month divided by the mean month. Months that are only partly covered at the start or end of the data are dropped.
- **Weekday index**: average daily revenue per weekday divided by the overall daily average. Days with no orders count as zero.
- **Discount effect** compares average units per order for Retail orders only, so bulk buyers do not distort it. It is observational.
- **Concentration**: the number of products needed to reach 80% of revenue.

## Limits
- Two years of data, so seasonal indices rest on two observations per month.
- No costs, so no margins.
- A real dataset would need cleaning first (see the `data-cleaning` project).

## Using your own data
`python -m salesanalysis --csv your.csv` needs the columns: `order_id, order_date, region, channel, segment, category, product, quantity, unit_price, discount, revenue`.
