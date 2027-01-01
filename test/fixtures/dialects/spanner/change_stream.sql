CREATE CHANGE STREAM OrderHistory FOR ALL;
CREATE CHANGE STREAM IF NOT EXISTS UnconfiguredStream;
CREATE CHANGE STREAM SummaryStream FOR Orders(), Customers(CustomerIdHash, ContactName), OrderLines;
CREATE CHANGE STREAM InventoryDeltas FOR catalog.Stock(Quantity, Price), catalog.Products()
    OPTIONS (
        value_capture_type = 'OLD_AND_NEW_VALUES',
        retention_period = '3d',
        exclude_ttl_deletes = true,
        allow_txn_exclusion = false
    );
CREATE CHANGE STREAM ArchivedUpdates FOR ALL
    OPTIONS (exclude_insert = true, exclude_delete = true);
CREATE CHANGE STREAM AuditStream OPTIONS (value_capture_type = 'NEW_ROW');

ALTER CHANGE STREAM UnconfiguredStream SET FOR ALL;
ALTER CHANGE STREAM SummaryStream SET FOR Orders(Units), Customers(), OrderLines;
ALTER CHANGE STREAM SummaryStream DROP FOR ALL;
ALTER CHANGE STREAM InventoryDeltas SET OPTIONS (
    value_capture_type = 'NEW_ROW_AND_OLD_VALUES', retention_period = NULL
);
ALTER CHANGE STREAM ArchivedUpdates SET OPTIONS (
    exclude_update = false, exclude_insert = null, allow_txn_exclusion = true
);
DROP CHANGE STREAM SummaryStream;
DROP CHANGE STREAM IF EXISTS InventoryDeltas;
