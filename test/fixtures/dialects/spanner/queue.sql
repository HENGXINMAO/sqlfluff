CREATE QUEUE IF NOT EXISTS OrderEvents (
    StoreId INT64 NOT NULL,
    EventId STRING(36) NOT NULL,
    Payload JSON NOT NULL
) PRIMARY KEY (StoreId, EventId),
  INTERLEAVE IN PARENT Stores ON DELETE CASCADE,
  OPTIONS (receive_mode = 'PULL', disable_delivery = TRUE);

CREATE QUEUE Notifications (
    CreatedAt TIMESTAMP NOT NULL OPTIONS (allow_commit_timestamp = TRUE),
    MessageId INT64 NOT NULL,
    Payload BYTES(MAX) NOT NULL
) PRIMARY KEY (CreatedAt DESC, MessageId),
  ROW DELETION POLICY (OLDER_THAN(CreatedAt, INTERVAL 7 DAY));

ALTER QUEUE OrderEvents SET OPTIONS (disable_send = TRUE, disable_delivery = FALSE);

ALTER QUEUE OrderEvents SET ON DELETE NO ACTION;

ALTER QUEUE OrderEvents SET INTERLEAVE IN Stores;

ALTER QUEUE Notifications ADD ROW DELETION POLICY (
    OLDER_THAN(CreatedAt, INTERVAL 14 DAY)
);

ALTER QUEUE Notifications REPLACE ROW DELETION POLICY (
    OLDER_THAN(CreatedAt, INTERVAL 3 DAY)
);

ALTER QUEUE Notifications DROP ROW DELETION POLICY;

DROP QUEUE IF EXISTS OrderEvents;

DROP QUEUE Notifications;
