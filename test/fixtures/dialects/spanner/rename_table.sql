ALTER TABLE Inventory ADD SYNONYM Stock;
ALTER TABLE Inventory DROP SYNONYM Stock;
ALTER TABLE Inventory RENAME TO WarehouseStock;
ALTER TABLE WarehouseStock RENAME TO Stock, ADD SYNONYM WarehouseStock;
RENAME TABLE Drafts TO Manuscripts;
RENAME TABLE Sales TO ArchivedSales, IncomingSales TO Sales;
