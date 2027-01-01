CREATE PROPERTY GRAPH IF NOT EXISTS Places
    NODE TABLES (Cities, Airports);

CREATE OR REPLACE PROPERTY GRAPH Travel
    NODE TABLES (
        Cities AS City KEY (CountryId, CityId)
            LABEL Destination PROPERTIES (Name, Population)
            LABEL Municipality PROPERTIES (CityId, CountryId),
        Airports AS Airport
            DEFAULT LABEL PROPERTIES ALL COLUMNS EXCEPT (OwnerId)
    )
    EDGE TABLES (
        AirportLocations
            SOURCE KEY (AirportId) REFERENCES Airport
            DESTINATION KEY (CountryId, CityId) REFERENCES City (CountryId, CityId)
            NO PROPERTIES,
        Flights AS Route KEY (OriginId, DestinationId, FlightNumber)
            SOURCE KEY (OriginId) REFERENCES Airport (AirportId)
            DESTINATION KEY (DestinationId) REFERENCES Airport (AirportId)
            LABEL Connection PROPERTIES (
                FlightNumber AS Code, DurationMinutes / 60.0 AS DurationHours
            )
    )
    OPTIONS (validate_element_key_uniqueness = TRUE);

CREATE PROPERTY GRAPH Social
    NODE TABLES (
        People PROPERTIES ARE ALL COLUMNS,
        Organizations DEFAULT LABEL OPTIONS (description = 'Registered companies')
            PROPERTIES (OrganizationId, Name OPTIONS (synonyms = ['CompanyName']))
    )
    EDGE TABLES (
        Employment
            SOURCE KEY (PersonId) REFERENCES People
            DESTINATION KEY (EmployerId) REFERENCES Organizations
            LABEL WorksFor NO PROPERTIES
    );

CREATE PROPERTY GRAPH Network
    NODE TABLES (
        Entities DYNAMIC LABEL (Kind) DYNAMIC PROPERTIES (Attributes)
    )
    EDGE TABLES (
        Connections
            SOURCE KEY (FromId) REFERENCES Entities (EntityId)
            DESTINATION KEY (ToId) REFERENCES Entities (EntityId)
            DYNAMIC LABEL (Kind) DYNAMIC PROPERTIES (Attributes)
    );

DROP PROPERTY GRAPH IF EXISTS Social;

DROP PROPERTY GRAPH Network;
