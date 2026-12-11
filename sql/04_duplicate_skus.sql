-- DQ check 4: duplicate SKUs (one code, two products — stock counts will double-count).
-- Case and surrounding spaces do not make a SKU different; blank SKUs
-- are grouped too, so two blank codes are flagged, not hidden.
SELECT upper(trim(sku)) AS sku, COUNT(*) AS products,
       GROUP_CONCAT(product_id) AS ids
FROM products GROUP BY upper(trim(sku)) HAVING COUNT(*) > 1;
