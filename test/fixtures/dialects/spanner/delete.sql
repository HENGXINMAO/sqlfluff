DELETE FROM Inventory WHERE Quantity = 0;
DELETE Orders WHERE OrderId = @order_id THEN RETURN *;
DELETE FROM Orders AS o
WHERE o.Status = 'expired'
THEN RETURN WITH ACTION AS Operation o.OrderId, o.CustomerId;

DELETE FROM Sessions@{FORCE_INDEX=ByExpiry} s
WHERE s.ExpiresAt < CURRENT_TIMESTAMP()
THEN RETURN s.SessionId, s.ExpiresAt AS Expired;

DELETE FROM Assignments a
WHERE NOT EXISTS (
    SELECT 1 FROM Teams AS t WHERE t.Id = a.TeamId
)
THEN RETURN WITH ACTION a.*;

DELETE FROM Tasks WHERE TRUE
THEN RETURN TaskId, CASE WHEN Complete THEN 'done' ELSE 'pending' END AS State;
