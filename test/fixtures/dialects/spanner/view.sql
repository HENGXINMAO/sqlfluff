CREATE VIEW DisplayCustomers SQL SECURITY INVOKER AS
SELECT CustomerId, DisplayName
FROM Customers
WHERE Active = TRUE;

CREATE OR REPLACE VIEW reporting.RecentTotals SQL SECURITY DEFINER AS
WITH RecentPurchases AS (
    SELECT CustomerId, Amount,
        CASE WHEN Refund THEN -Amount ELSE Amount END AS Net
    FROM Purchases
    WHERE PurchasedAt >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
)
SELECT c.CustomerId, c.DisplayName, SUM(p.Net) AS Total
FROM Customers AS c
JOIN RecentPurchases AS p ON c.CustomerId = p.CustomerId
GROUP BY c.CustomerId, c.DisplayName;

DROP VIEW IF EXISTS reporting.RecentTotals;
