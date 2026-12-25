# Data Quality Report (raw data)

Rows: 541,909 (matches the expected 541,909). Columns: 8.

Date range: 2010-12-01 08:26:00 to 2011-12-09 12:50:00.

## Columns

| column | dtype | missing | missing_pct | unique |
|---|---|---|---|---|
| InvoiceNo | string | 0 | 0.0 | 25900 |
| StockCode | string | 0 | 0.0 | 4070 |
| Description | string | 1454 | 0.27 | 4223 |
| Quantity | int64 | 0 | 0.0 | 722 |
| InvoiceDate | datetime64[us] | 0 | 0.0 | 23260 |
| UnitPrice | float64 | 0 | 0.0 | 1630 |
| CustomerID | Int64 | 135080 | 24.93 | 4372 |
| Country | string | 0 | 0.0 | 38 |

## Potential issues (flags overlap, so do not add them up)

| issue | rows | pct |
|---|---|---|
| Missing CustomerID | 135080 | 24.927 |
| Missing Description | 1454 | 0.268 |
| Exact duplicate (extra copies) | 5268 | 0.972 |
| Cancelled invoice (C prefix) | 9288 | 1.714 |
| Adjustment invoice (A prefix) | 3 | 0.001 |
| Negative quantity | 10624 | 1.96 |
| Negative quantity, not cancelled | 1336 | 0.247 |
| Cancelled, quantity not negative | 0 | 0.0 |
| Zero quantity | 0 | 0.0 |
| Zero unit price | 2515 | 0.464 |
| Negative unit price | 2 | 0.0 |
| Non-standard stock code | 2995 | 0.553 |

## Consistency checks

| check | count |
|---|---|
| Invoices with more than one CustomerID | 0 |
| Invoices with more than one timestamp | 43 |
| Invoices with more than one country | 0 |
| Stock codes with several descriptions | 650 |
| Customers with several countries | 8 |

## Numeric summary

| statistic | Quantity | UnitPrice |
|---|---|---|
| count | 541909.0 | 541909.0 |
| mean | 9.55 | 4.61 |
| std | 218.08 | 96.76 |
| min | -80995.0 | -11062.06 |
| 1% | -2.0 | 0.19 |
| 25% | 1.0 | 1.25 |
| 50% | 3.0 | 2.08 |
| 75% | 10.0 | 4.13 |
| 99% | 100.0 | 18.0 |
| max | 80995.0 | 38970.0 |

## Non-standard stock codes (top 30)

| StockCode | rows | example_description | total_quantity |
|---|---|---|---|
| POST | 1256 | POSTAGE | 6353 |
| DOT | 710 | DOTCOM POSTAGE | 1707 |
| M | 571 | Manual | 3164 |
| C2 | 144 | CARRIAGE | 290 |
| D | 77 | Discount | -1194 |
| S | 63 | SAMPLES | -59 |
| BANK CHARGES | 37 | Bank Charges | -13 |
| AMAZONFEE | 34 | AMAZON FEE | -30 |
| CRUK | 16 | CRUK Commission | -16 |
| DCGSSGIRL | 13 | GIRLS PARTY BAG | 47 |
| DCGSSBOY | 11 | BOYS PARTY BAG | 47 |
| gift_0001_20 | 10 | Dotcomgiftshop Gift Voucher £20.00 | 20 |
| gift_0001_10 | 9 | Dotcomgiftshop Gift Voucher £10.00 | 39 |
| gift_0001_30 | 8 | Dotcomgiftshop Gift Voucher £30.00 | 37 |
| DCGS0003 | 5 | BOXED GLASS ASHTRAY | -3 |
| gift_0001_50 | 4 | Dotcomgiftshop Gift Voucher £50.00 | 4 |
| PADS | 4 | PADS TO MATCH ALL CUSHIONS | 4 |
| B | 3 | Adjust bad debt | 3 |
| gift_0001_40 | 3 | Dotcomgiftshop Gift Voucher £40.00 | 3 |
| DCGS0070 | 2 | CAMOUFLAGE DOG COLLAR | -7 |
| DCGS0069 | 2 | OOH LA LA DOGS COLLAR | -4 |
| DCGS0076 | 2 | SUNJAR LED NIGHT NIGHT LIGHT | 3 |
| DCGS0057 | 1 | <NA> | -6 |
| DCGS0004 | 1 | HAYNES CAMPER SHOULDER BAG | 1 |
| DCGS0055 | 1 | <NA> | -1 |
| DCGS0072 | 1 | <NA> | -1 |
| DCGS0071 | 1 | <NA> | -2 |
| DCGS0067 | 1 | ebay | -11 |
| DCGS0068 | 1 | ebay | -10 |
| DCGS0066P | 1 | <NA> | -3 |
