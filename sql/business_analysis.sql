
-- ============================================================
-- ZIPTTO NIGHT OWL: BUSINESS ANALYSIS
-- All 12 business questions
-- Analysis launch date: 28 September 2026
-- Night period: 00:00–03:59 IST
-- ============================================================


-- Q1: Total delivered orders after cleaning

SELECT
    COUNT(*) AS total_delivered_orders
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0;


-- Q2: Net GMV by standardized city since launch

WITH delivered AS (
    SELECT
        order_id,
        CASE
            WHEN LOWER(city_clean) IN ('bangalore','bengaluru','blr')
                THEN 'Bengaluru'
            WHEN LOWER(city_clean) IN ('bombay','mumbai')
                THEN 'Mumbai'
            WHEN LOWER(city_clean) IN ('gurgaon','gurugram')
                THEN 'Gurugram'
            WHEN LOWER(city_clean) IN ('hyd','hyderabad')
                THEN 'Hyderabad'
        END AS city,
        gmv
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
),
city_gmv AS (
    SELECT city, SUM(gmv) AS delivered_gmv
    FROM delivered
    GROUP BY city
),
refunds AS (
    SELECT
        d.city,
        SUM(r.gmv) AS refund_gmv
    FROM orders r
    JOIN delivered d
      ON r.order_id = d.order_id || '-R'
    WHERE r.status = 'REFUNDED'
    GROUP BY d.city
)
SELECT
    d.city,
    ROUND(d.delivered_gmv, 2) AS delivered_gmv,
    ROUND(COALESCE(r.refund_gmv, 0), 2) AS refund_gmv,
    ROUND(d.delivered_gmv + COALESCE(r.refund_gmv, 0), 2) AS net_gmv
FROM city_gmv d
LEFT JOIN refunds r ON d.city = r.city
ORDER BY net_gmv DESC;


-- Q3: Percentage of post-launch delivered orders that are Night

SELECT
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
            THEN 1 ELSE 0
        END
    ) AS night_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_percentage
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
  AND created_at_ist >= '2026-09-28';


-- Q4: Average order value (AOV) for Day vs Night

SELECT
    CASE
        WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
  AND created_at_ist >= '2026-09-28'
GROUP BY time_period
ORDER BY time_period;


-- Q5: On-time delivery percentage for Day vs Night

SELECT
    CASE
        WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS time_period,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS on_time_percentage
FROM orders
WHERE status = 'DELIVERED'
  AND is_test = 0
  AND created_at_ist >= '2026-09-28'
GROUP BY time_period
ORDER BY time_period;


-- Q6: Contribution margin per order for Day vs Night
-- Includes refunds, rider costs, packaging and fixed Night store costs.
-- Fixed cost includes every enabled store for every calendar night
-- in the post-launch analysis period, including zero-order nights.

WITH delivered AS (
    SELECT
        *,
        CAST(substr(created_at_ist, 12, 2) AS INTEGER) AS order_hour,
        CASE
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS time_period
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
),
revenue_cost AS (
    SELECT
        d.time_period,
        COUNT(*) AS total_orders,
        SUM(0.22 * (d.gmv - COALESCE(d.discount, 0))
            + COALESCE(d.delivery_fee, 0)) AS order_revenue,
        SUM(rc.rider_cost_per_order) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost
    FROM delivered d
    JOIN rider_costs rc
      ON d.order_hour = rc.hour
    GROUP BY d.time_period
),
refund_impact AS (
    SELECT
        d.time_period,
        SUM(
            0.22 * (COALESCE(r.gmv, 0) - COALESCE(r.discount, 0))
            + COALESCE(r.delivery_fee, 0)
        ) AS refund_impact
    FROM orders r
    JOIN delivered d
      ON r.order_id = d.order_id || '-R'
    WHERE r.status = 'REFUNDED'
    GROUP BY d.time_period
),
night_dates AS (
    SELECT COUNT(DISTINCT substr(created_at_ist, 1, 10)) AS total_nights
    FROM delivered
),
fixed_cost AS (
    SELECT
        COUNT(*) * 2300.0 * (SELECT total_nights FROM night_dates)
            AS total_night_store_cost
    FROM stores
    WHERE night_enabled = 1
)
SELECT
    c.time_period,
    c.total_orders,
    ROUND(c.order_revenue, 2) AS order_revenue,
    ROUND(c.rider_cost, 2) AS rider_cost,
    ROUND(c.packaging_cost, 2) AS packaging_cost,
    ROUND(COALESCE(r.refund_impact, 0), 2) AS refund_impact,
    ROUND(
        CASE WHEN c.time_period = 'Night'
        THEN f.total_night_store_cost ELSE 0 END, 2
    ) AS night_store_cost,
    ROUND(
        c.order_revenue
        + COALESCE(r.refund_impact, 0)
        - c.rider_cost
        - c.packaging_cost
        - CASE WHEN c.time_period = 'Night'
               THEN f.total_night_store_cost ELSE 0 END,
        2
    ) AS contribution_margin,
    ROUND(
        (
            c.order_revenue
            + COALESCE(r.refund_impact, 0)
            - c.rider_cost
            - c.packaging_cost
            - CASE WHEN c.time_period = 'Night'
                   THEN f.total_night_store_cost ELSE 0 END
        ) / c.total_orders,
        2
    ) AS contribution_margin_per_order
FROM revenue_cost c
LEFT JOIN refund_impact r
    ON c.time_period = r.time_period
CROSS JOIN fixed_cost f
ORDER BY c.time_period;


-- Q7: City with the lowest Night contribution margin per order

WITH night_orders AS (
    SELECT
        order_id,
        gmv,
        discount,
        delivery_fee,
        created_at_ist,
        CAST(substr(created_at_ist, 12, 2) AS INTEGER) AS order_hour,
        CASE
            WHEN LOWER(city_clean) IN ('bangalore','bengaluru','blr')
                THEN 'Bengaluru'
            WHEN LOWER(city_clean) IN ('bombay','mumbai')
                THEN 'Mumbai'
            WHEN LOWER(city_clean) IN ('gurgaon','gurugram')
                THEN 'Gurugram'
            WHEN LOWER(city_clean) IN ('hyd','hyderabad')
                THEN 'Hyderabad'
        END AS city
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER)
          BETWEEN 0 AND 3
),
city_revenue AS (
    SELECT
        n.city,
        COUNT(*) AS total_orders,
        SUM(0.22 * (n.gmv - COALESCE(n.discount, 0))
            + COALESCE(n.delivery_fee, 0)) AS order_revenue,
        SUM(rc.rider_cost_per_order) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost
    FROM night_orders n
    JOIN rider_costs rc ON n.order_hour = rc.hour
    GROUP BY n.city
),
city_refunds AS (
    SELECT
        n.city,
        SUM(
            0.22 * (COALESCE(r.gmv, 0) - COALESCE(r.discount, 0))
            + COALESCE(r.delivery_fee, 0)
        ) AS refund_impact
    FROM orders r
    JOIN night_orders n
      ON r.order_id = n.order_id || '-R'
    WHERE r.status = 'REFUNDED'
    GROUP BY n.city
),
night_dates AS (
    SELECT COUNT(DISTINCT substr(created_at_ist, 1, 10)) AS total_nights
    FROM night_orders
),
city_stores AS (
    SELECT
        CASE
            WHEN LOWER(city) IN ('bangalore','bengaluru','blr')
                THEN 'Bengaluru'
            WHEN LOWER(city) IN ('bombay','mumbai')
                THEN 'Mumbai'
            WHEN LOWER(city) IN ('gurgaon','gurugram')
                THEN 'Gurugram'
            WHEN LOWER(city) IN ('hyd','hyderabad')
                THEN 'Hyderabad'
        END AS city,
        COUNT(*) AS enabled_stores
    FROM stores
    WHERE night_enabled = 1
    GROUP BY 1
),
final_results AS (
    SELECT
        c.city,
        c.total_orders,
        c.order_revenue,
        c.rider_cost,
        c.packaging_cost,
        COALESCE(r.refund_impact, 0) AS refund_impact,
        COALESCE(s.enabled_stores, 0) * 2300.0
            * (SELECT total_nights FROM night_dates) AS fixed_cost
    FROM city_revenue c
    LEFT JOIN city_refunds r ON c.city = r.city
    LEFT JOIN city_stores s ON c.city = s.city
)
SELECT
    city,
    total_orders,
    ROUND(order_revenue, 2) AS order_revenue,
    ROUND(rider_cost, 2) AS rider_cost,
    ROUND(packaging_cost, 2) AS packaging_cost,
    ROUND(refund_impact, 2) AS refund_impact,
    ROUND(fixed_cost, 2) AS fixed_store_cost,
    ROUND(
        order_revenue + refund_impact
        - rider_cost - packaging_cost - fixed_cost, 2
    ) AS contribution_margin,
    ROUND(
        (order_revenue + refund_impact
        - rider_cost - packaging_cost - fixed_cost) / total_orders, 2
    ) AS contribution_margin_per_order
FROM final_results
ORDER BY contribution_margin_per_order ASC;


-- Q8: Night repeat customer rate

WITH night_customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS repeat_customer_percentage
FROM night_customer_orders;


-- Q9: Refund rate for Day vs Night
-- Refunds are attributed to the original delivered order's period.

WITH delivered AS (
    SELECT
        order_id,
        gmv,
        CASE
            WHEN CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS time_period
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
),
refunds AS (
    SELECT
        d.time_period,
        SUM(ABS(r.gmv)) AS refunded_gmv
    FROM orders r
    JOIN delivered d
      ON r.order_id = d.order_id || '-R'
    WHERE r.status = 'REFUNDED'
    GROUP BY d.time_period
),
delivered_gmv AS (
    SELECT
        time_period,
        SUM(gmv) AS total_gmv
    FROM delivered
    GROUP BY time_period
)
SELECT
    d.time_period,
    ROUND(d.total_gmv, 2) AS delivered_gmv,
    ROUND(COALESCE(r.refunded_gmv, 0), 2) AS refunded_gmv,
    ROUND(
        100.0 * COALESCE(r.refunded_gmv, 0) / d.total_gmv,
        2
    ) AS refund_rate_percentage
FROM delivered_gmv d
LEFT JOIN refunds r
    ON d.time_period = r.time_period
ORDER BY d.time_period;


-- Q10: Number of extra raw rows removed due to repeated order IDs
-- This is different from the count of exact duplicate rows.

SELECT
    COUNT(*) AS raw_order_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS extra_rows_removed
FROM raw_orders;


-- Q11: Number of raw rows with UTC timestamps

SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE source_system = 'legacy_pos'
  AND created_at LIKE '%Z';


-- Q12: Night orders per assigned customer by experiment group
-- This is an intention-to-treat style metric using all assigned users.

WITH assigned_users AS (
    SELECT
        customer_id,
        experiment_group
    FROM experiment_assignment
),
night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_test = 0
      AND created_at_ist >= '2026-09-28'
      AND CAST(substr(created_at_ist, 12, 2) AS INTEGER) BETWEEN 0 AND 3
    GROUP BY customer_id
),
group_metrics AS (
    SELECT
        a.experiment_group,
        COUNT(*) AS assigned_customers,
        SUM(COALESCE(n.night_order_count, 0)) AS night_orders,
        AVG(COALESCE(n.night_order_count, 0) * 1.0)
            AS night_orders_per_assigned_customer
    FROM assigned_users a
    LEFT JOIN night_orders n
      ON a.customer_id = n.customer_id
    GROUP BY a.experiment_group
)
SELECT
    experiment_group,
    assigned_customers,
    night_orders,
    ROUND(night_orders_per_assigned_customer, 4)
        AS night_orders_per_assigned_customer
FROM group_metrics
ORDER BY experiment_group;
