-- Change: move totes off inactive conveyor location CONV-B07 to recovery lane.
-- 1. Check (expect 3 rows)
SELECT tote_id, location FROM totes WHERE location = 'CONV-B07';
-- 2. Fix, inside a transaction, only after approval
BEGIN;
UPDATE totes SET location = 'CONV-A01', updated_at = CURRENT_TIMESTAMP WHERE location = 'CONV-B07';
-- 3. Verify row count = 3, then COMMIT; otherwise ROLLBACK;
COMMIT;
