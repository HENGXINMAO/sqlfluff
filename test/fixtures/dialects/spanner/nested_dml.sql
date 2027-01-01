INSERT OR UPDATE INTO OrderTotals (OrderId, Total)
SELECT o.OrderId, SUM(
    CASE WHEN li.Cancelled THEN 0 ELSE li.Amount END
)
FROM Orders AS o
JOIN LineItems AS li ON o.OrderId = li.OrderId
WHERE o.CustomerId = @customer_id
GROUP BY o.OrderId
THEN RETURN WITH ACTION AS Operation OrderId, Total;

UPDATE Orders AS o
SET Status = CASE
    WHEN o.DeliveredAt IS NOT NULL THEN 'complete'
    ELSE 'open'
END
WHERE o.CustomerId IN (
    SELECT CustomerId FROM Customers WHERE Region = @region
)
THEN RETURN OrderId, CASE WHEN Status = 'complete' THEN TRUE ELSE FALSE END AS Done;

DELETE FROM LineItems
WHERE NOT EXISTS (
    SELECT 1 FROM Orders AS o WHERE o.OrderId = LineItems.OrderId
)
THEN RETURN OrderId, ProductId;
