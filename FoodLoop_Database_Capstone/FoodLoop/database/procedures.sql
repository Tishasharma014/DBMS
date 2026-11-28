USE foodloop_db;
DELIMITER //
CREATE PROCEDURE get_donor_summary(IN p_donor_id INT)
BEGIN
 SELECT status,COUNT(*) AS donation_count,COALESCE(SUM(quantity),0) AS total_quantity
 FROM donations WHERE donor_id=p_donor_id GROUP BY status;
END//
DELIMITER ;
