USE foodloop_db;
-- Run after creating sample accounts and donations.
SHOW TABLES;
SELECT * FROM users;
SELECT * FROM donations;
SELECT d.food_name,u.name AS donor,c.category_name
FROM donations d JOIN users u ON u.user_id=d.donor_id
JOIN food_categories c ON c.category_id=d.category_id;
SELECT category_id,COUNT(*) FROM donations GROUP BY category_id;
SELECT * FROM donations WHERE quantity > (SELECT AVG(quantity) FROM donations);
SELECT available_donation_quantity(1);
CALL get_donor_summary(1);
EXPLAIN SELECT * FROM donations WHERE status='available' AND use_by_at>NOW();
