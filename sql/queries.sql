-- Business queries. Each comment states the purpose; output columns are named in the SELECT.

-- Q1: Headline revenue (finance)
SELECT SUM(CASE WHEN line_value>0 THEN line_value ELSE 0 END) gross, -SUM(CASE WHEN line_value<0 THEN line_value ELSE 0 END) returns_value, SUM(line_value) net FROM order_items;

-- Q2: Order count and average order value
SELECT COUNT(DISTINCT invoice_no) orders, ROUND(SUM(line_value)/COUNT(DISTINCT invoice_no),2) aov FROM order_items WHERE quantity>0;

-- Q3: Monthly net revenue trend
SELECT DATE_FORMAT(o.order_date,'%Y-%m') mth, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY mth ORDER BY mth;

-- Q4: Month-over-month growth
WITH m AS (SELECT DATE_FORMAT(o.order_date,'%Y-%m') mth, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY mth) SELECT mth, net, ROUND(100*(net-LAG(net) OVER (ORDER BY mth))/LAG(net) OVER (ORDER BY mth),2) growth_pct FROM m;

-- Q5: Quarterly revenue
SELECT YEAR(o.order_date) yr, QUARTER(o.order_date) qtr, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY yr,qtr ORDER BY yr,qtr;

-- Q6: Running total of revenue
WITH m AS (SELECT DATE_FORMAT(o.order_date,'%Y-%m') mth, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY mth) SELECT mth, SUM(net) OVER (ORDER BY mth) running_net FROM m;

-- Q7: Peak weekdays
SELECT DAYNAME(o.order_date) day_name, SUM(i.line_value) gross FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity > 0 GROUP BY day_name ORDER BY gross DESC;

-- Q8: Peak hours
SELECT HOUR(o.order_date) hr, COUNT(DISTINCT o.invoice_no) orders, SUM(i.line_value) gross FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity > 0 GROUP BY hr ORDER BY hr;

-- Q9: Top products by revenue
SELECT p.description, SUM(i.line_value) net FROM order_items i JOIN products p USING (stock_code) GROUP BY p.stock_code, p.description ORDER BY net DESC LIMIT 10;

-- Q10: Top products by units
SELECT p.description, SUM(i.quantity) units FROM order_items i JOIN products p USING (stock_code) GROUP BY p.stock_code, p.description ORDER BY units DESC LIMIT 10;

-- Q11: Product revenue rank per quarter
WITH s AS (SELECT QUARTER(o.order_date) qtr, YEAR(o.order_date) yr, i.stock_code, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY yr,qtr,i.stock_code), r AS (SELECT *, DENSE_RANK() OVER (PARTITION BY yr,qtr ORDER BY net DESC) rnk FROM s) SELECT * FROM r WHERE rnk<=3 ORDER BY yr,qtr,rnk;

-- Q12: Products never returned (500+ units)
SELECT i.stock_code, SUM(i.quantity) units FROM order_items i WHERE NOT EXISTS (SELECT 1 FROM order_items r WHERE r.stock_code=i.stock_code AND r.quantity<0) GROUP BY i.stock_code HAVING units>=500 ORDER BY units DESC;

-- Q13: Highest product return rates
SELECT stock_code, SUM(GREATEST(quantity,0)) sold, -SUM(LEAST(quantity,0)) returned, ROUND(-SUM(LEAST(quantity,0))/SUM(GREATEST(quantity,0)),3) rate FROM order_items GROUP BY stock_code HAVING sold>=500 ORDER BY rate DESC LIMIT 10;

-- Q14: Monthly returns value
SELECT DATE_FORMAT(o.order_date,'%Y-%m') mth, -SUM(i.line_value) returns_value FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity<0 GROUP BY mth ORDER BY mth;

-- Q15: Country performance
SELECT o.country, COUNT(DISTINCT o.invoice_no) invoices, COUNT(DISTINCT o.customer_id) customers, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY o.country ORDER BY net DESC;

-- Q16: Markets above average revenue
WITH c AS (SELECT o.country, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY o.country) SELECT * FROM c WHERE net>(SELECT AVG(net) FROM c);

-- Q17: Top product in each market
WITH s AS (SELECT o.country, i.stock_code, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) GROUP BY o.country,i.stock_code), r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY country ORDER BY net DESC) rn FROM s) SELECT country, stock_code, net FROM r WHERE rn=1;

-- Q18: Customer purchase frequency distribution
SELECT orders_per_customer, COUNT(*) customers FROM (SELECT customer_id, COUNT(*) orders_per_customer FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL GROUP BY customer_id) f GROUP BY orders_per_customer ORDER BY orders_per_customer;

-- Q19: Repeat purchase rate
SELECT ROUND(100*AVG(n>1),2) repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL GROUP BY customer_id) f;

-- Q20: Top customers and revenue share
WITH s AS (SELECT o.customer_id, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) WHERE o.customer_id IS NOT NULL GROUP BY o.customer_id) SELECT customer_id, net, ROUND(100*net/SUM(net) OVER (),3) share_pct, RANK() OVER (ORDER BY net DESC) rnk FROM s ORDER BY rnk LIMIT 20;

-- Q21: Spending quintiles
WITH s AS (SELECT o.customer_id, SUM(i.line_value) net FROM order_items i JOIN orders o USING (invoice_no) WHERE o.customer_id IS NOT NULL GROUP BY o.customer_id HAVING net>0), q AS (SELECT *, NTILE(5) OVER (ORDER BY net DESC) quintile FROM s) SELECT quintile, COUNT(*) customers, SUM(net) revenue FROM q GROUP BY quintile;

-- Q22: Inactive customers (90+ days)
SELECT customer_id, DATEDIFF((SELECT MAX(order_date) FROM orders), MAX(order_date)) days_inactive FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL GROUP BY customer_id HAVING days_inactive>90 ORDER BY days_inactive DESC;

-- Q23: Days between purchases
WITH x AS (SELECT customer_id, DATEDIFF(order_date, LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)) gap FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL) SELECT ROUND(AVG(gap),1) avg_gap_days FROM x WHERE gap>0;

-- Q24: Monthly new versus returning customers
WITH a AS (SELECT DISTINCT customer_id, DATE_FORMAT(order_date,'%Y-%m') mth FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL), f AS (SELECT customer_id, MIN(mth) first_mth FROM a GROUP BY customer_id) SELECT a.mth, SUM(a.mth=f.first_mth) new_customers, SUM(a.mth>f.first_mth) returning_customers FROM a JOIN f USING (customer_id) GROUP BY a.mth ORDER BY a.mth;

-- Q25: Cohort retention
WITH a AS (SELECT DISTINCT customer_id, EXTRACT(YEAR_MONTH FROM order_date) ym FROM orders WHERE is_cancelled=0 AND customer_id IS NOT NULL), f AS (SELECT customer_id, MIN(ym) cohort FROM a GROUP BY customer_id) SELECT f.cohort, PERIOD_DIFF(a.ym,f.cohort) month_no, COUNT(*) customers FROM a JOIN f USING (customer_id) GROUP BY f.cohort, month_no ORDER BY f.cohort, month_no;

-- Q26: Basket size by market
SELECT country, ROUND(AVG(n),1) avg_lines FROM (SELECT o.country, o.invoice_no, COUNT(*) n FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity > 0 GROUP BY o.country,o.invoice_no) b GROUP BY country ORDER BY avg_lines DESC;

-- Q27: Frequently bought pairs (cross-selling)
WITH b AS (SELECT DISTINCT i.invoice_no, i.stock_code FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity>0 AND o.order_date>='2011-09-01') SELECT a.stock_code product_a, c.stock_code product_b, COUNT(*) invoices FROM b a JOIN b c ON a.invoice_no=c.invoice_no AND a.stock_code<c.stock_code GROUP BY product_a, product_b HAVING invoices>=100 ORDER BY invoices DESC LIMIT 20;

-- Q28: Unidentified versus identified sales
SELECT CASE WHEN o.customer_id IS NULL THEN 'Unidentified' ELSE 'Identified' END status, COUNT(DISTINCT o.invoice_no) invoices, SUM(i.line_value) gross FROM order_items i JOIN orders o USING (invoice_no) WHERE i.quantity > 0 GROUP BY status;

