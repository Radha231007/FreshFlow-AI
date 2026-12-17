-- FRESHFLOW AI
-- MARKET INSIGHTS

-- 1. Top 10 commodities in Tamil Nadu
-- based on average modal price

SELECT
    commodity,
    ROUND(AVG(modal_price), 2) AS average_modal_price,
    COUNT(*) AS market_records
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY commodity
ORDER BY average_modal_price DESC
LIMIT 10;

-- 2. Highest average-price market for each commodity in Tamil Nadu

WITH market_analysis AS (
    SELECT
        commodity,
        market,
        ROUND(AVG(modal_price), 2) AS average_modal_price,
        ROW_NUMBER() OVER (
            PARTITION BY commodity
            ORDER BY AVG(modal_price) DESC
        ) AS market_rank
    FROM market_prices
    WHERE LOWER(state) = 'tamil nadu'
    GROUP BY commodity, market
)
SELECT
    commodity,
    market,
    average_modal_price
FROM market_analysis
WHERE market_rank = 1
ORDER BY average_modal_price DESC
LIMIT 15;

-- 3. Market records available in each Tamil Nadu district

SELECT
    district,
    COUNT(*) AS total_market_records,
    COUNT(DISTINCT market) AS number_of_markets
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY district
ORDER BY total_market_records DESC;

-- 4. Top 10 Tamil Nadu markets by commodity records

SELECT
    district,
    market,
    COUNT(*) AS total_commodity_records,
    COUNT(DISTINCT commodity) AS different_commodities
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY district, market
ORDER BY total_commodity_records DESC
LIMIT 10;