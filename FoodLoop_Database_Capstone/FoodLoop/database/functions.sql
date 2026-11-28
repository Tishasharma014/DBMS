USE foodloop_db;
DELIMITER //
CREATE FUNCTION available_donation_quantity(p_donation_id INT)
RETURNS DECIMAL(10,2)
READS SQL DATA
BEGIN
 DECLARE v_quantity DECIMAL(10,2);
 SELECT CASE WHEN status='available' AND use_by_at > NOW() THEN quantity ELSE 0 END
 INTO v_quantity FROM donations WHERE donation_id=p_donation_id;
 RETURN COALESCE(v_quantity,0);
END//
DELIMITER ;
