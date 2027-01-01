CREATE SEQUENCE InvoiceNumbers BIT_REVERSED_POSITIVE;
CREATE SEQUENCE IF NOT EXISTS ParcelIds
    BIT_REVERSED_POSITIVE START COUNTER WITH 50000 SKIP RANGE 10, 100;
CREATE SEQUENCE Accounting.PaymentIds
    OPTIONS (
        sequence_kind = 'bit_reversed_positive',
        skip_range_min = 1,
        skip_range_max = 1024,
        start_with_counter = 1025
    );
CREATE SEQUENCE DefaultSequence;

ALTER SEQUENCE InvoiceNumbers SKIP RANGE -10, 10;
ALTER SEQUENCE InvoiceNumbers NO SKIP RANGE;
ALTER SEQUENCE InvoiceNumbers RESTART COUNTER WITH 2500;
ALTER SEQUENCE ParcelIds SKIP RANGE 300, 400 RESTART COUNTER WITH 800;
ALTER SEQUENCE Accounting.PaymentIds SET OPTIONS (skip_range_min = NULL, skip_range_max = NULL);

DROP SEQUENCE IF EXISTS InvoiceNumbers;
DROP SEQUENCE Accounting.PaymentIds;
