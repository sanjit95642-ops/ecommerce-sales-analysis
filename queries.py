"""Step 2: the SQL questions. Sales figures use delivered orders and exclude freight."""
import sqlite3
import pandas as pd

MONTHLY_REVENUE = """
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       ROUND(SUM(i.price), 2) AS revenue,
       COUNT(DISTINCT o.order_id) AS orders
FROM orders o
JOIN items i ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month
"""

TOP_CATEGORIES = """
SELECT COALESCE(c.product_category_name_english, 'unknown') AS category,
       ROUND(SUM(i.price), 2) AS revenue
FROM items i
JOIN orders o ON o.order_id = i.order_id
LEFT JOIN products p ON p.product_id = i.product_id
LEFT JOIN categories c ON c.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10
"""

# One row per real person. customer_id changes with every order, customer_unique_id does not.
RFM = """
WITH order_value AS (
    SELECT order_id, SUM(price) AS value FROM items GROUP BY order_id
),
latest AS (
    SELECT MAX(order_purchase_timestamp) AS day FROM orders WHERE order_status = 'delivered'
)
SELECT c.customer_unique_id AS customer,
       CAST(julianday((SELECT day FROM latest))
            - julianday(MAX(o.order_purchase_timestamp)) AS INTEGER) AS recency_days,
       COUNT(*) AS frequency,
       ROUND(SUM(v.value), 2) AS monetary
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_value v ON v.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
"""

# Average the reviews first, because some orders have more than one.
DELIVERY_REVIEWS = """
WITH r AS (
    SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
)
SELECT CASE WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date)
            THEN 'Late' ELSE 'On time' END AS delivery,
       COUNT(*) AS orders,
       ROUND(AVG(r.score), 2) AS avg_score
FROM orders o
JOIN r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery
"""


def run(sql):
    with sqlite3.connect("olist.db") as con:
        return pd.read_sql(sql, con)


def segment(rfm):
    """Label customers. Most Olist buyers order once, so frequency is just one-time or repeat."""
    big = rfm["monetary"] >= rfm["monetary"].quantile(0.75)
    recent = rfm["recency_days"] <= 180
    rfm = rfm.assign(segment="Lapsed one-time")
    rfm.loc[recent, "segment"] = "Recent one-time"
    rfm.loc[big, "segment"] = "High spender, one-time"
    rfm.loc[rfm["frequency"] > 1, "segment"] = "Repeat"
    return rfm
