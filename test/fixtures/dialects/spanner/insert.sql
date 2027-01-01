INSERT OR IGNORE INTO my_table (id) VALUES ('item-1');
INSERT OR UPDATE Orders (OrderId, Quantity, SubmittedAt)
VALUES (@id, @quantity, PENDING_COMMIT_TIMESTAMP());
INSERT INTO Stock (ItemId, Label, Quantity)
VALUES (1, 'Primary', 2), (2, 'Secondary', DEFAULT)
THEN RETURN ItemId, Quantity;
INSERT OR UPDATE INTO sales.Orders (OrderId, Quantity, Price)
VALUES (1, 3, 100), (2, 5, 200)
THEN RETURN WITH ACTION AS Operation OrderId, Quantity * Price AS Amount;

INSERT OR IGNORE INTO Accounts (AccountId, Email, Active)
SELECT AccountId, LOWER(Email), CASE WHEN Disabled THEN FALSE ELSE TRUE END
FROM PendingAccounts
WHERE Email IS NOT NULL
THEN RETURN WITH ACTION *;

INSERT CopyTable (ItemId, ItemName)
SELECT ItemId, ItemName FROM OriginalTable WHERE Visible = TRUE;

INSERT INTO Purchases (PurchaseId, Discount)
VALUES (@id, CASE WHEN @is_premium THEN 20 ELSE 0 END)
ASSERT_ROWS_MODIFIED 1 THEN RETURN PurchaseId, Discount;

INSERT INTO Inventory (Sku, Available, UpdatedAt)
VALUES ('item-104', 5, CURRENT_TIMESTAMP())
THEN RETURN * EXCEPT (UpdatedAt);

INSERT INTO Profiles (ProfileId, Name, Email)
VALUES (1, 'Kai', 'EXAMPLE@EXAMPLE.ORG')
THEN RETURN * REPLACE (LOWER(Email) AS Email);
