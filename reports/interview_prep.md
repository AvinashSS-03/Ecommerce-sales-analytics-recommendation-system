# Interview preparation
## 30 seconds
I built an e-commerce analytics system on 541,909 retail transaction lines: cleaning, SQL analysis,
RFM segmentation with K-Means and an item-based recommender, shown in a Streamlit app. On a time-based test
the recommender's precision at 10 for new products was 0.094, about twice a popularity baseline.
## 1 minute
Add: the business questions; net revenue £9.77m; missing CustomerID kept for sales but not customer analysis;
four segments, where 706 high-value customers bring 64% of identified net spend; SQL totals matched Python;
limits: no cost or campaign data, one year only.
## Walkthrough and architecture
Follow the flow in INTEGRATION.md: for each arrow say the input, the decision, the check.
## Resume bullets
- Built a reproducible Python pipeline cleaning 541,909 retail lines and reconciled revenue with SQL over a 4-table schema and 28 queries.
- Segmented 4,320 customers using RFM and K-Means, finding 16% of them accounted for 64% of identified net spend.
- Developed an item-based recommender with time-split precision@10 of 0.094 versus 0.047 for popularity (new items).

## Project questions
1. Why this project? It links analysis to decisions: retention, cross-sell, stock planning.
2. Grain of the data? One product line on an invoice.
3. Biggest quality issue? 24.9% of rows lack CustomerID.
4. Why keep them? They are real sales.
5. Duplicates? Removed 5,268 extra copies, an assumption since there is no line ID.
6. Cancellations? Kept as returns for net revenue.
7. Non-product codes? Postage, fees and adjustments were removed from product revenue after review.
8. Does that change revenue? Yes, the figures are product revenue only, excluding postage.
9. Outliers? Kept, inspected; two huge orders were cancelled.
10. Gross versus net? Gross is sales lines; net subtracts returns.
11. AOV? Gross sales divided by sales invoices: £518.
12. Why is median order lower? Right skew.
13. Seasonality claim? Only a November peak in one year.
14. How validated? Tests and SQL-Python reconciliation.
## Python
15. Why nullable Int64? Integer IDs with missing values.
16. merge versus join? merge matches columns; join defaults to the index.
17. apply versus vectorised? Vectorised is usually much faster.
18. loc versus iloc? Labels versus positions.
19. What does groupby do? Split, apply, combine.
20. Saving memory? Right dtypes, only needed columns, sparse matrices.
21. Why pickle? Keeps dtypes and loads fast; only load trusted files.
22. Why a random seed? Reproducibility.
23. What is a pytest fixture? Reusable test setup.
24. Why modules instead of one notebook? Reuse, testing, fewer hidden states.
## SQL
25. WHERE versus HAVING? Rows before grouping versus groups after.
26. INNER versus LEFT JOIN? Matches only versus all left rows.
27. What is a CTE? A named subquery for one statement.
28. RANK versus DENSE_RANK? RANK leaves gaps after ties.
29. ROW_NUMBER use? Top item per group.
30. MoM growth? LAG over monthly totals.
31. Why indexes? Faster lookups at the cost of writes and space.
32. Primary versus foreign key? Identity versus reference.
33. Why normalise? Avoid repeated, conflicting values.
34. Why DECIMAL for money? Exact arithmetic.
35. NULL customer and COUNT? COUNT(column) ignores NULL.
## Machine learning
36. Why RFM? Small, explainable behaviour summary.
37. Why log transform? Heavy skew would dominate distances.
38. Why scale? K-Means uses Euclidean distance.
39. Elbow method? Look for diminishing inertia gains.
40. Silhouette? Cohesion versus separation, from -1 to 1.
41. Why K=4 if K=2 scores higher? Actionability, with stable enough clusters; it is a judgement.
42. Stability? Refit on bootstrap samples and compare with adjusted Rand index.
43. Accuracy of clustering? Not applicable without labels.
44. K-Means weaknesses? Assumes compact similar-sized clusters; sensitive to outliers.
45. Item-based CF? Recommend items bought by similar sets of customers.
46. Why cosine? Adjusts for item popularity on binary vectors.
47. Why binary? Wholesale quantities would dominate.
48. Cold start? Popular items; new products cannot be recommended by CF.
49. Why time split? A random split leaks future behaviour.
50. Why two protocols? Repeat buying is easier than discovery.
51. Why is recall low? Customers buy many items and only 10 are shown.
52. Coverage? Variety of the catalogue recommended.
## Business
53. Whom to retain first? High-value customers whose recency is rising.
54. Give them discounts? Test first; margin is unknown.
55. How to prove the recommender earns money? Online A/B test on net revenue per visitor.
56. Why might return rate mislead? One cancelled bulk order can dominate it.
57. Unidentified sales? Improve sign-in or ID capture.
## Challenges and solutions
Mixed code types (read as text); missing IDs (separate datasets); skew (log); sparse data (sparse matrices);
huge cancelled orders (net spend and documented); choosing K (several measures plus business use).
