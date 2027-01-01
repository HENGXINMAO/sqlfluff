ALTER INDEX ByEmail ADD STORED COLUMN FullName;
ALTER INDEX ByEmail DROP STORED COLUMN FullName;
ALTER INDEX ByExternalId ADD STORED COLUMN LastChanged OPTIONS (locality_group = 'cold_data');
DROP INDEX IF EXISTS ByExternalId;
DROP INDEX ProductsByCategory;
