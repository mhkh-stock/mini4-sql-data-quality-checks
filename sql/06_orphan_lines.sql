-- DQ check 6: order lines pointing at a product or an order that does
-- not exist. Either orphan breaks every join that trusts the line.
SELECT l.line_id, l.order_id, l.product_id FROM order_lines l
LEFT JOIN products p ON p.product_id = l.product_id
LEFT JOIN orders o ON o.order_id = l.order_id
WHERE p.product_id IS NULL OR o.order_id IS NULL;
