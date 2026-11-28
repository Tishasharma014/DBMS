USE foodloop_db;
-- Demonstration only: use a valid request_id and run in a test database.
START TRANSACTION;
SELECT request_id,status FROM donation_requests WHERE request_id=1 FOR UPDATE;
UPDATE donation_requests SET status='approved',reviewed_at=NOW()
WHERE request_id=1 AND status='pending';
-- In a complete operational workflow, also reserve the related donation
-- and create the collection record within this same transaction.
COMMIT;

-- Rollback demonstration:
START TRANSACTION;
UPDATE donations SET status='cancelled' WHERE donation_id=-1;
ROLLBACK;
