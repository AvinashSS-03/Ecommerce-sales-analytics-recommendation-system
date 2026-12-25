# Findings and marketing strategy (measured on UCI Online Retail, Dec 2010 to 9 Dec 2011)

## Observed findings
- Gross product revenue £10,247,219; returns £475,901; net £9,771,318.
- 19,773 sales orders; average order £518 (median £302, so large orders pull the mean up).
- 65.3% of identified customers bought more than once. The top 20% produced 73.8% of identified-customer net spend.
- UK is 84.8% of net revenue; then Netherlands, EIRE, Germany, France.
- November 2011 was the peak month (£1.43m net). December 2011 covers only 9 days.
- Thursday and Tuesday lead weekday revenue; there are no Saturday transactions. 10:00 to 15:59 is the busiest window.
- 14.7% of gross sales have no CustomerID.
- Two very large orders (74,215 and 80,995 units) were cancelled. They inflate gross revenue and returns, and the return rate of those two products.

## Segments (K=4)
| Segment | Customers | Revenue share | Avg recency (days) | Avg frequency | Avg net spend | Proposed action (hypothesis) |
|---|---|---|---|---|---|---|
| High-value loyal | 706 | 64.4% | 12 | 13.7 | £7,541 | Loyalty programme, early access; avoid blanket discounts |
| Mid-value regulars | 1,186 | 24.0% | 65 | 4.2 | £1,674 | Cross-sell, replenishment reminders |
| Recent low-spend | 886 | 5.1% | 22 | 1.9 | £472 | Second/third purchase journey |
| Lapsed low-value | 1,542 | 6.6% | 193 | 1.3 | £352 | Low-cost reactivation email |

## Cross-selling and bundles
Herb markers (Rosemary, Thyme, Parsley, Mint, Basil) occur together far more than chance
(for example Rosemary with Thyme: 221 invoices, 92% confidence, lift 77). Test a set.
Regency teacup colours are close neighbours in the recommender. See product_pairs.csv.

## Promotion timing
Plan stock and campaigns for September to November. One year of data cannot prove seasonality.

## How to validate (A/B test)
1. Pick one segment and randomly split it into control and treatment.
2. Primary metric: net revenue per customer. Guardrails: return rate, unsubscribes.
3. Fix sample size (power 80%, significance 5%) and duration before starting.
4. Compare once at the end.

No discount level, margin or campaign effect can be estimated: the data has no cost,
discount or response fields.

## Limitations
One year, one retailer, many wholesale-like orders; duplicates removed by assumption;
recency counts a purchase even if later cancelled; returns of pre-December-2010 purchases
lower net revenue; product pairs are association, not causation.
