UPDATE Inventory SET Quantity = Quantity + 1 WHERE ItemId = @id;
UPDATE Inventory AS i
SET Quantity = i.Quantity - @reserved, LastChanged = PENDING_COMMIT_TIMESTAMP()
WHERE i.ItemId = @item AND i.Quantity >= @reserved
THEN RETURN i.ItemId, i.Quantity AS Remaining;

UPDATE Users u
SET DisplayName = DEFAULT,
    Tier = CASE WHEN u.Score >= 100 THEN 'gold' ELSE 'silver' END
WHERE u.Enabled AND u.LastSeen IS NOT NULL
THEN RETURN WITH ACTION AS Operation u.UserId, u.Tier;

UPDATE Customers@{FORCE_INDEX=CustomerEmail}
SET Active = TRUE
WHERE Email = @email
THEN RETURN *;

UPDATE Stock s
SET Quantity = (
    SELECT SUM(d.Quantity) FROM Deliveries AS d WHERE d.Sku = s.Sku
)
WHERE EXISTS (
    SELECT 1 FROM Deliveries AS d WHERE d.Sku = s.Sku
)
THEN RETURN s.Sku, s.Quantity;

UPDATE Venues
SET TicketPrices = [10, 20, 30]
WHERE VenueId = 1 THEN RETURN * EXCEPT (InternalNotes);
