@{USE_ADDITIONAL_PARALLELISM=TRUE}
SELECT SKU, DisplayName FROM Products WHERE TenantId = @tenant;

SELECT c.CustomerId, c.Email
FROM Customers@{FORCE_INDEX=CustomerEmail} AS c
WHERE c.Email = @email;

@{OPTIMIZER_VERSION=6, OPTIMIZER_STATISTICS_PACKAGE='latest'}
SELECT c.CustomerId, SUM(i.Amount) AS Total
FROM Customers@{FORCE_INDEX=_BASE_TABLE} c
JOIN Invoices@{FORCE_INDEX=ByCustomer} i ON i.CustomerId = c.CustomerId
WHERE i.Amount > @floor
GROUP BY c.CustomerId;

SELECT *
FROM catalog.Products@{FORCE_INDEX=ByTag, SEEKABLE_KEY_SIZE=1}
WHERE Tag = @tag;

@{LOCK_SCANNED_RANGES=exclusive}
UPDATE Inventory SET Quantity = Quantity - 1 WHERE ItemId = @id;

@{LOCK_SCANNED_RANGES=exclusive}
DELETE FROM Reservations WHERE UserId = @user_id;

SELECT ItemId FROM Products@{FORCE_INDEX=`ByPrice`}
WHERE Price BETWEEN @low AND @high;
