# Power BI build guide
Get Data > Text/CSV: load every file in dashboard/data. Set CustomerID to whole number, dates to Date,
StockCode to Text.

## Relationships (one-to-many, single direction)
dim_date[Date] > fact_sales[Date]; dim_product[StockCode] > fact_sales[StockCode];
dim_customer[CustomerID] > fact_sales[CustomerID]. product_pairs stays unrelated.
Mark dim_date as a date table. Sort DayName by DayNo.

## DAX measures
    Gross Revenue = CALCULATE(SUM(fact_sales[TransactionValue]), fact_sales[TransactionType]="Sale")
    Returns Value = -CALCULATE(SUM(fact_sales[TransactionValue]), fact_sales[TransactionType]="Return")
    Net Revenue = SUM(fact_sales[TransactionValue])
    Orders = CALCULATE(DISTINCTCOUNT(fact_sales[InvoiceNo]), fact_sales[TransactionType]="Sale")
    Customers = CALCULATE(DISTINCTCOUNTNOBLANK(fact_sales[CustomerID]), fact_sales[TransactionType]="Sale")
    AOV = DIVIDE([Gross Revenue], [Orders])
    MoM Growth % = VAR prev = CALCULATE([Net Revenue], DATEADD(dim_date[Date], -1, MONTH))
        RETURN DIVIDE([Net Revenue] - prev, prev)
    Repeat Rate % = VAR t = FILTER(VALUES(fact_sales[CustomerID]), NOT ISBLANK(fact_sales[CustomerID]) && [Orders] > 0)
        RETURN DIVIDE(COUNTROWS(FILTER(t, [Orders] > 1)), COUNTROWS(t))
    Units Sold = CALCULATE(SUM(fact_sales[Quantity]), fact_sales[TransactionType]="Sale")
    Return Rate % = DIVIDE(-CALCULATE(SUM(fact_sales[Quantity]), fact_sales[TransactionType]="Return"), [Units Sold])

## Must match with no filters
Gross 10,247,219 | Returns 475,901 | Net 9,771,318 | Orders 19,773 | Customers 4,334 | AOV 518 | Repeat 65.3%

## Pages (slicers on each: Date, Country)
1. Executive: cards (gross, net, orders, customers, AOV); line of net revenue and MoM growth by MonthStart.
2. Sales: column by Quarter; bar by Country; matrix DayName x Hour of Gross Revenue with colour scale; returns by month.
3. Product: top 10 bars by Net Revenue and by Units Sold; table of Return Rate % (filter Units Sold >= 500); product_pairs table.
4. Customer: repeat-rate card; spend histogram (bin dim_customer[Monetary]); donut of customers by segment; bar of
   revenue (SUM dim_customer[Monetary]) by segment; table of Recency, Frequency, Monetary averages.
5. Marketing: High-value list; Mid-value regulars with Recency > 60 (retention); pairs (cross-sell); text box with
   the hypotheses and A/B plan from reports/business_report.md.
Segments use the whole period, so a Date slicer does not recalculate them; state this on pages 4 and 5.
