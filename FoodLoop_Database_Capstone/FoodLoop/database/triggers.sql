USE foodloop_db;
DELIMITER //
CREATE TRIGGER trg_donation_request_notification
AFTER INSERT ON donation_requests
FOR EACH ROW
BEGIN
 DECLARE v_donor_id INT;
 SELECT donor_id INTO v_donor_id FROM donations WHERE donation_id=NEW.donation_id;
 INSERT INTO notifications(user_id,title,message)
 VALUES(v_donor_id,'New donation request',CONCAT('A recipient requested donation #',NEW.donation_id,'.'));
END//
CREATE TRIGGER trg_request_approved_notification
AFTER UPDATE ON donation_requests
FOR EACH ROW
BEGIN
 IF NEW.status='approved' AND OLD.status <> 'approved' THEN
  INSERT INTO notifications(user_id,title,message)
  VALUES(NEW.recipient_id,'Request approved',CONCAT('Your request #',NEW.request_id,' has been approved.'));
 END IF;
END//
DELIMITER ;
