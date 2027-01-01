CREATE TABLE my_table (
    id STRING(MAX) NOT NULL
) PRIMARY KEY (id);

CREATE TABLE IF NOT EXISTS accounts.Customers (
    CustomerId UUID NOT NULL DEFAULT (NEW_UUID()),
    RegionCode STRING(12) NOT NULL,
    DisplayName STRING(MAX),
    LoginCount INT64 NOT NULL DEFAULT (0),
    Avatar BYTES(MAX),
    Address JSON,
    EmailVerified BOOL DEFAULT (FALSE),
    CreatedAt TIMESTAMP NOT NULL DEFAULT (CURRENT_TIMESTAMP()),
    ModifiedAt TIMESTAMP OPTIONS (allow_commit_timestamp = true),
    CONSTRAINT LoginCountValid CHECK (LoginCount >= 0),
    SYNONYM (Clients)
) PRIMARY KEY (CustomerId);

CREATE TABLE Accounts (
    AccountId INT64 NOT NULL PRIMARY KEY,
    Nickname STRING(80) NOT NULL,
    Balance NUMERIC,
    LastLogin DATE,
    Metadata BYTES(2048),
    Labels ARRAY<STRING(60)> NOT NULL,
    Notes STRING(MAX) OPTIONS (locality_group = 'cold_data')
);

CREATE TABLE Features (
    FeatureId INT64 NOT NULL,
    Embedding ARRAY<FLOAT32>(vector_length=>768),
    DenseVector ARRAY<FLOAT64>(vector_length => 128) NOT NULL,
    Ranking FLOAT32,
    Score FLOAT64,
    Flags ARRAY<BOOL>,
    ReferenceIds ARRAY<INT64>,
    Details customer.v1.FeatureInfo,
    Sources ARRAY<customer.v1.Source>,
    Payloads ARRAY<BYTES(MAX)>
) PRIMARY KEY (FeatureId);

CREATE TABLE `Order` (
    `Key` STRING(32) NOT NULL,
    `Select` STRING(MAX),
    `From` ARRAY<STRING(MAX)>
) PRIMARY KEY (`Key` ASC);

CREATE TABLE GlobalSettings (
    LastRun TIMESTAMP,
    Active BOOL NOT NULL DEFAULT (TRUE)
) PRIMARY KEY ();

CREATE TABLE KeyOnly (
    RecordId STRING(64) NOT NULL,
) PRIMARY KEY (RecordId);

CREATE TABLE Venues (
    VenueKey INT64 NOT NULL,
    Location STRING(MAX) NOT NULL PLACEMENT KEY,
    AreaCode STRING(8)
) PRIMARY KEY (VenueKey);

CREATE TABLE ArchivedEvents (
    EventId INT64 NOT NULL,
    Body BYTES(MAX),
    RecordedAt TIMESTAMP NOT NULL
) PRIMARY KEY (EventId),
    ROW DELETION POLICY (OLDER_THAN(RecordedAt, INTERVAL 180 DAY)),
    OPTIONS (locality_group = 'archive');
