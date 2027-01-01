CREATE DATABASE storefront;
ALTER DATABASE storefront SET OPTIONS (default_leader = 'us-central1');
ALTER DATABASE `customer-data` SET OPTIONS (
    default_sequence_kind = 'bit_reversed_positive',
    version_retention_period = '3d',
    optimizer_version = 6
);
ALTER DATABASE storefront SET OPTIONS (default_leader = null);
CREATE SCHEMA sales;
CREATE SCHEMA IF NOT EXISTS support;
DROP SCHEMA IF EXISTS sales;
DROP SCHEMA support;
