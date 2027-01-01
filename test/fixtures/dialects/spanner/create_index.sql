CREATE INDEX ByEmail ON Customers (Email);
CREATE UNIQUE INDEX IF NOT EXISTS ByExternalId
    ON Customers (TenantId, ExternalId DESC)
    STORING (DisplayName, JoinedAt);
CREATE NULL_FILTERED INDEX ProductByCode
    ON catalog.Products (ProductCode ASC)
    OPTIONS (locality_group = 'hot_data');
CREATE UNIQUE NULL_FILTERED INDEX ByWarehouseSku
    ON Inventory (WarehouseId ASC, Sku DESC)
    STORING (Quantity, LastUpdated),
    INTERLEAVE IN Warehouses;
CREATE INDEX ActiveAccounts ON Accounts (Region, ClosedAt)
    STORING (Notes) WHERE ClosedAt IS NOT NULL AND Region IS NOT NULL;
CREATE INDEX OrderByDate ON OrderLines (OrderId, ChangedAt DESC)
    WHERE ChangedAt IS NOT NULL,
    INTERLEAVE IN Orders OPTIONS (locality_group = 'cold_data');
CREATE INDEX ByNormalizedEmail ON Customers ((LOWER(Email)), CustomerId DESC);
CREATE UNIQUE INDEX ByTagPrefix ON Assets (TenantId, (SUBSTR(Tag, 1, 12)) ASC);
