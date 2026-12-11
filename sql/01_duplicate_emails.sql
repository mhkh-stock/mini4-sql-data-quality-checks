-- DQ check 1: duplicate customer emails (same email, more than one customer).
-- Case and surrounding spaces do not make an email different, and a
-- blank email is missing contact info (check 2), not a duplicate.
SELECT lower(trim(email)) AS email, COUNT(*) AS customers,
       GROUP_CONCAT(customer_id) AS ids
FROM customers
WHERE email IS NOT NULL AND trim(email) <> ''
GROUP BY lower(trim(email)) HAVING COUNT(*) > 1;
