USE foodloop_db;
CREATE INDEX idx_donations_status_expiry ON donations(status,use_by_at);
CREATE INDEX idx_donations_area ON donations(pickup_area);
CREATE INDEX idx_donations_category ON donations(category_id);
CREATE INDEX idx_requests_recipient_status ON donation_requests(recipient_id,status);
CREATE INDEX idx_users_role_status ON users(role,account_status);
-- Demonstrate index usage:
EXPLAIN SELECT donation_id,food_name FROM donations
WHERE status='available' AND use_by_at > NOW() AND pickup_area LIKE 'Central%';
