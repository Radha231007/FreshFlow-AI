
-- FRESHFLOW AI
-- DATA QUALITY CHECKS

-- 1. Check total records
SELECT COUNT(*) AS total_records
FROM market_prices;

-- 2. Check missing values
SELECT COUNT(*) AS missing_price_records
FROM market_prices
WHERE state IS NULL
   OR commodity IS NULL
   OR arrival_date IS NULL
   OR min_price IS NULL
   OR max_price IS NULL
   OR modal_price IS NULL;

-- 3. Check invalid price ranges
SELECT COUNT(*) AS invalid_price_records
FROM market_prices
WHERE min_price > modal_price
   OR modal_price > max_price;

-- 4. Check duplicate records
SELECT COUNT(*) AS duplicate_records
FROM (
    SELECT
        state, district, market, commodity,
        variety, grade, arrival_date,
        min_price, max_price, modal_price
    FROM market_prices
    GROUP BY
        state, district, market, commodity,
        variety, grade, arrival_date,
        min_price, max_price, modal_price
    HAVING COUNT(*) > 1
) AS duplicates;
