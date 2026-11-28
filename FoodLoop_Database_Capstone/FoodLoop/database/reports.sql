USE foodloop_db;
-- 1. Donations by category
SELECT c.category_name,COUNT(d.donation_id) donation_count,COALESCE(SUM(d.quantity),0) total_quantity
FROM food_categories c LEFT JOIN donations d ON d.category_id=c.category_id
GROUP BY c.category_id,c.category_name ORDER BY donation_count DESC;

-- 2. Request outcome summary
SELECT status,COUNT(*) AS request_count FROM donation_requests GROUP BY status;

-- 3. Donors with more than two listings
SELECT u.name,COUNT(d.donation_id) AS listing_count
FROM users u JOIN donations d ON d.donor_id=u.user_id
GROUP BY u.user_id,u.name HAVING COUNT(d.donation_id)>2;

-- 4. Available food that expires soon
SELECT food_name,quantity,unit,use_by_at FROM donations
WHERE status='available' AND use_by_at BETWEEN NOW() AND DATE_ADD(NOW(),INTERVAL 24 HOUR)
ORDER BY use_by_at;

-- 5. Organizations with approved requests
SELECT u.name,COUNT(*) approved_requests
FROM users u JOIN donation_requests r ON r.recipient_id=u.user_id
WHERE r.status='approved' GROUP BY u.user_id,u.name;
