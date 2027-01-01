INSERT INTO Counters (CounterId, Total)
VALUES (@id, 1)
ON CONFLICT DO NOTHING;

INSERT INTO Counters (CounterId, Total)
VALUES (@id, 1)
ON CONFLICT (CounterId) DO UPDATE SET Total = Counters.Total + 1
THEN RETURN WITH ACTION AS Operation CounterId, Total;

INSERT INTO Stock AS Target (LocationId, Sku, Price, Notes)
VALUES (10, 'bicycle', 80, 'new'), (10, 'helmet', 45, 'new')
ON CONFLICT (LocationId, Sku) DO UPDATE
SET Price = EXCLUDED.Price, Notes = DEFAULT
WHERE Target.Price <> EXCLUDED.Price
THEN RETURN WITH ACTION LocationId, Sku, Price;

INSERT INTO Customers (CustomerId, Email, LastSeen)
VALUES (25, @email, CURRENT_TIMESTAMP())
ON CONFLICT ON UNIQUE CONSTRAINT UniqueCustomerEmail
DO UPDATE SET LastSeen = EXCLUDED.LastSeen
ASSERT_ROWS_MODIFIED 1
THEN RETURN CustomerId, Email;

INSERT INTO ActiveItems (ItemId, Title)
(SELECT ItemId, Title FROM NewItems WHERE Enabled)
ON CONFLICT (ItemId) DO NOTHING
THEN RETURN ItemId;

INSERT INTO Totals (AccountId, Amount)
VALUES (@account_id, @amount)
ON CONFLICT (AccountId)
DO UPDATE SET Amount = CASE
    WHEN EXCLUDED.Amount > Totals.Amount THEN EXCLUDED.Amount
    ELSE Totals.Amount
END
THEN RETURN WITH ACTION AS ChangeKind Amount;
