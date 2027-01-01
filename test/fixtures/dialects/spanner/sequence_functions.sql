SELECT
    GET_NEXT_SEQUENCE_VALUE(SEQUENCE InvoiceNumbers) AS InvoiceId,
    GET_INTERNAL_SEQUENCE_STATE(SEQUENCE accounting.ReceiptNumbers) AS ReceiptState;

INSERT INTO Tickets (TicketId, Title)
VALUES (GET_NEXT_SEQUENCE_VALUE(SEQUENCE TicketNumbers), @title)
THEN RETURN TicketId;

SELECT sequence, COALESCE(sequence, @fallback) AS Position
FROM Events
ORDER BY sequence;
