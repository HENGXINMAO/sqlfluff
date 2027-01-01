CREATE TABLE OrderLines (
    OrderId INT64 NOT NULL,
    LineNo INT64 NOT NULL,
    ProductId INT64,
    Quantity INT64,
    CHECK (Quantity IS NULL OR Quantity > 0),
    FOREIGN KEY (ProductId) REFERENCES Products (ProductId)
) PRIMARY KEY (OrderId, LineNo ASC),
    INTERLEAVE IN PARENT Orders ON DELETE CASCADE;

CREATE TABLE OrderLineEvents (
    OrderId INT64 NOT NULL,
    LineNo INT64 NOT NULL,
    EventTime TIMESTAMP NOT NULL,
    EventId INT64 NOT NULL,
    Details JSON,
    CONSTRAINT ParentLine FOREIGN KEY (OrderId, LineNo)
        REFERENCES OrderLines (OrderId, LineNo) ON DELETE NO ACTION ENFORCED
) PRIMARY KEY (OrderId, LineNo ASC, EventTime DESC, EventId),
    INTERLEAVE IN PARENT OrderLines ON DELETE NO ACTION,
    ROW DELETION POLICY (OLDER_THAN(EventTime, INTERVAL 90 DAY));

CREATE TABLE CustomerNotes (
    CustomerId INT64 NOT NULL,
    NoteId INT64 NOT NULL,
    NoteBody STRING(MAX),
    CreatedAt TIMESTAMP NOT NULL
) PRIMARY KEY (CustomerId, NoteId),
    INTERLEAVE IN Customers,
    ROW DELETION POLICY (OLDER_THAN(CreatedAt, INTERVAL 30 DAY)),
    OPTIONS (locality_group = 'cold_data');

CREATE TABLE Shipments (
    ShipmentId INT64 NOT NULL,
    AddressId INT64,
    CarrierId INT64,
    VendorId INT64,
    CONSTRAINT DeliveryAddress FOREIGN KEY (AddressId)
        REFERENCES Addresses (AddressId) ON DELETE SET NULL,
    CONSTRAINT CarrierReference FOREIGN KEY (CarrierId)
        REFERENCES Carriers (CarrierId) NOT ENFORCED,
    FOREIGN KEY (VendorId) REFERENCES Vendors (VendorId) ON DELETE CASCADE
) PRIMARY KEY (ShipmentId);
