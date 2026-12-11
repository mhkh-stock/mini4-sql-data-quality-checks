-- DQ check 2: customers missing email or phone (unreachable customers).
-- Blank / whitespace-only values count as missing, not as contact info.
SELECT customer_id, name, email, phone FROM customers
WHERE email IS NULL OR trim(email) = ''
   OR phone IS NULL OR trim(phone) = '';
