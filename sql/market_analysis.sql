
-- FreshFlow AI
-- Agricultural Market Price Analysis
-- Dataset: 12 December 2026

-- 1. Top 10 commodities by average modal price

SELECT
    commodity,
    ROUND(AVG(modal_price), 2) AS average_modal_price
FROM market_prices
GROUP BY commodity
ORDER BY average_modal_price DESC
LIMIT 10;

-- 2. Highest average-priced commodity in each state

WITH commodity_prices AS (
    SELECT
        state,
        commodity,
        ROUND(AVG(modal_price), 2) AS average_modal_price,
        ROW_NUMBER() OVER (
            PARTITION BY state
            ORDER BY AVG(modal_price) DESC
        ) AS rank_number
    FROM market_prices
    GROUP BY state, commodity
)
SELECT
    state,
    commodity,
    average_modal_price
FROM commodity_prices
WHERE rank_number = 1
ORDER BY state;

-- 3. Top 10 commodities in Tamil Nadu

SELECT
    commodity,
    ROUND(AVG(modal_price), 2) AS average_modal_price,
    COUNT(*) AS market_records
FROM market_prices
WHERE LOWER(state) = 'tamil nadu'
GROUP BY commodity
ORDER BY average_modal_price DESC
LIMIT 10;

-- 4. Highest-priced market for each commodity in Tamil Nadu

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
