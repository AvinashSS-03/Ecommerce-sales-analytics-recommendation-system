# SQL results (first 8 rows of each)

## Q1: Headline revenue (finance) (1 rows)
```
      gross returns_value        net
10247219.32     475901.16 9771318.16
```

## Q2: Order count and average order value (1 rows)
```
 orders    aov
  19773 518.24
```

## Q3: Monthly net revenue trend (13 rows)
```
    mth       net
2010-12 758090.50
2011-01 578855.19
2011-02 499464.35
2011-03 679329.21
2011-04 482061.93
2011-05 731004.77
2011-06 723845.14
2011-07 676812.08
```

## Q4: Month-over-month growth (13 rows)
```
    mth       net growth_pct
2010-12 758090.50       None
2011-01 578855.19     -23.64
2011-02 499464.35     -13.72
2011-03 679329.21      36.01
2011-04 482061.93     -29.04
2011-05 731004.77      51.64
2011-06 723845.14      -0.98
2011-07 676812.08      -6.50
```

## Q5: Quarterly revenue (5 rows)
```
  yr  qtr        net
2010    4  758090.50
2011    1 1757648.75
2011    2 1936911.84
2011    3 2389441.75
2011    4 2929225.32
```

## Q6: Running total of revenue (13 rows)
```
    mth running_net
2010-12   758090.50
2011-01  1336945.69
2011-02  1836410.04
2011-03  2515739.25
2011-04  2997801.18
2011-05  3728805.95
2011-06  4452651.09
2011-07  5129463.17
```

## Q7: Peak weekdays (6 rows)
```
 day_name      gross
 Thursday 2131596.38
  Tuesday 2085015.32
Wednesday 1782348.34
   Friday 1767087.26
   Monday 1682860.52
   Sunday  798311.50
```

## Q8: Peak hours (15 rows)
```
 hr  orders      gross
  6       1       4.25
  7      29   30469.21
  8     565  279297.68
  9    1471  955710.16
 10    2339 1401724.03
 11    2373 1196814.90
 12    3204 1412893.97
 13    2730 1220350.18
```

## Q9: Top products by revenue (10 rows)
```
                       description       net
          REGENCY CAKESTAND 3 TIER 164459.49
WHITE HANGING HEART T-LIGHT HOLDER  99790.93
                     PARTY BUNTING  98243.88
           JUMBO BAG RED RETROSPOT  92175.79
                RABBIT NIGHT LIGHT  66661.63
    PAPER CHAIN KIT 50'S CHRISTMAS  63715.24
     ASSORTED COLOUR BIRD ORNAMENT  58792.42
                     CHILLI LIGHTS  53746.66
```

## Q10: Top products by units (10 rows)
```
                       description units
                    POPCORN HOLDER 56427
 WORLD WAR 2 GLIDERS ASSTD DESIGNS 53751
           JUMBO BAG RED RETROSPOT 47256
     ASSORTED COLOUR BIRD ORNAMENT 36282
   PACK OF 72 RETROSPOT CAKE CASES 36016
WHITE HANGING HEART T-LIGHT HOLDER 35355
                RABBIT NIGHT LIGHT 30631
            MINI PAINT SET VINTAGE 26437
```

## Q11: Product revenue rank per quarter (15 rows)
```
 qtr   yr stock_code      net  rnk
   4 2010      22423 26722.16    1
   4 2010     85123A  9877.82    2
   4 2010     84029E  9291.73    3
   1 2011      22423 39051.89    1
   1 2011     85123A 25910.31    2
   1 2011     85099B 20598.92    3
   2 2011      22502 44841.53    1
   2 2011      47566 41869.34    2
```

## Q12: Products never returned (500+ units) (416 rows)
```
stock_code units
     16014 13328
     20668 12883
     84568 12442
     23310 12050
     84212 10315
     22610  9572
     16045  8900
     21985  8775
```

## Q13: Highest product return rates (10 rows)
```
stock_code  sold returned  rate
     23843 80995    80995 1.000
     84347  9461     9376 0.991
     23166 78033    74494 0.955
     23113  1154      946 0.820
     23055   657      432 0.658
     23056   963      579 0.601
     23057   773      433 0.560
    47566B  2578     1424 0.552
```

## Q14: Monthly returns value (13 rows)
```
    mth returns_value
2010-12      17547.86
2011-01      91525.05
2011-02       8335.52
2011-03      10504.30
2011-04      33316.06
2011-05       8948.23
2011-06      13713.84
2011-07      11407.26
```

## Q15: Country performance (38 rows)
```
       country  invoices  customers        net
United Kingdom     20930       3942 8281390.36
   Netherlands        96          9  283479.54
          EIRE       347          3  259380.02
       Germany       578         95  200619.66
        France       441         87  182076.60
     Australia        67          9  136922.50
   Switzerland        68         21   52483.05
         Spain       100         30   51746.65
```

## Q16: Markets above average revenue (3 rows)
```
       country        net
          EIRE  259380.02
   Netherlands  283479.54
United Kingdom 8281390.36
```

## Q17: Top product in each market (38 rows)
```
        country stock_code     net
      Australia      23084 3375.84
        Austria      22584  302.40
        Bahrain      23076  120.00
        Belgium      22326 1181.40
         Brazil      22423  175.20
         Canada      37370  534.24
Channel Islands      22423  517.80
         Cyprus      22827  580.00
```

## Q18: Customer purchase frequency distribution (57 rows)
```
 orders_per_customer  customers
                   1       1505
                   2        831
                   3        502
                   4        395
                   5        236
                   6        173
                   7        139
                   8         98
```

## Q19: Repeat purchase rate (1 rows)
```
repeat_pct
     65.27
```

## Q20: Top customers and revenue share (20 rows)
```
 customer_id       net share_pct  rnk
       14646 278778.02     3.373    1
       18102 259657.30     3.141    2
       17450 189575.53     2.294    3
       14911 128768.24     1.558    4
       12415 123638.18     1.496    5
       14156 113685.77     1.375    6
       17511  88138.20     1.066    7
       16684  65920.12     0.798    8
```

## Q21: Spending quintiles (5 rows)
```
 quintile  customers    revenue
        1        864 6098826.36
        2        864 1168659.19
        3        864  573679.73
        4        864  299866.41
        5        864  128605.63
```

## Q22: Inactive customers (90+ days) (1449 rows)
```
 customer_id  days_inactive
       12791            373
       13065            373
       13747            373
       14142            373
       14237            373
       14729            373
       15165            373
       15350            373
```

## Q23: Days between purchases (1 rows)
```
avg_gap_days
        45.9
```

## Q24: Monthly new versus returning customers (13 rows)
```
    mth new_customers returning_customers
2010-12           884                   0
2011-01           416                 323
2011-02           380                 377
2011-03           452                 521
2011-04           300                 553
2011-05           284                 770
2011-06           242                 748
2011-07           187                 759
```

## Q25: Cohort retention (91 rows)
```
 cohort  month_no  customers
 201012         0        884
 201012         1        323
 201012         2        286
 201012         3        339
 201012         4        320
 201012         5        352
 201012         6        320
 201012         7        308
```

## Q26: Basket size by market (38 rows)
```
    country avg_lines
        RSA      57.0
  Singapore      53.8
    Lebanon      45.0
     Cyprus      42.9
  Hong Kong      39.3
Switzerland      38.5
     Israel      36.5
        USA      35.8
```

## Q27: Frequently bought pairs (cross-selling) (20 rows)
```
product_a product_b  invoices
    22086     22910       436
    22577     22578       366
    22726     22727       318
    23300     23301       305
    23203    85099B       300
    22112     22114       284
    23343     23344       281
    22865     22866       274
```

## Q28: Unidentified versus identified sales (2 rows)
```
      status  invoices      gross
  Identified     18402 8737227.64
Unidentified      1371 1509991.68
```