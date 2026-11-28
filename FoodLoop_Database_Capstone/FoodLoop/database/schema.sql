CREATE DATABASE IF NOT EXISTS foodloop_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE foodloop_db;

CREATE TABLE users (
 user_id INT AUTO_INCREMENT PRIMARY KEY,
 name VARCHAR(120) NOT NULL,
 email VARCHAR(190) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL,
 phone VARCHAR(25),
 role ENUM('donor','recipient','admin') NOT NULL,
 account_status ENUM('pending','verified','rejected') NOT NULL DEFAULT 'pending',
 is_active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE organizations (
 organization_id INT AUTO_INCREMENT PRIMARY KEY,
 user_id INT NOT NULL UNIQUE,
 organization_name VARCHAR(180) NOT NULL,
 address VARCHAR(300) NOT NULL,
 verification_status ENUM('pending','verified','rejected') NOT NULL DEFAULT 'pending',
 verified_at DATETIME NULL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_org_user FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE food_categories (
 category_id INT AUTO_INCREMENT PRIMARY KEY,
 category_name VARCHAR(80) NOT NULL UNIQUE,
 description VARCHAR(255)
);

CREATE TABLE donations (
 donation_id INT AUTO_INCREMENT PRIMARY KEY,
 donor_id INT NOT NULL,
 category_id INT NOT NULL,
 food_name VARCHAR(150) NOT NULL,
 description TEXT NOT NULL,
 quantity DECIMAL(10,2) NOT NULL CHECK(quantity > 0),
 unit ENUM('kg','meals','packets','boxes','litres') NOT NULL,
 food_type ENUM('Vegetarian','Non-vegetarian','Vegan','Other') NOT NULL,
 prepared_at DATETIME NOT NULL,
 use_by_at DATETIME NOT NULL,
 pickup_address VARCHAR(300) NOT NULL,
 pickup_area VARCHAR(120) NOT NULL,
 status ENUM('available','reserved','collected','expired','cancelled') NOT NULL DEFAULT 'available',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 CONSTRAINT fk_donation_donor FOREIGN KEY(donor_id) REFERENCES users(user_id),
 CONSTRAINT fk_donation_category FOREIGN KEY(category_id) REFERENCES food_categories(category_id),
 CONSTRAINT chk_useby CHECK(use_by_at > prepared_at)
);

CREATE TABLE donation_requests (
 request_id INT AUTO_INCREMENT PRIMARY KEY,
 donation_id INT NOT NULL,
 recipient_id INT NOT NULL,
 requested_quantity DECIMAL(10,2) NOT NULL CHECK(requested_quantity > 0),
 message VARCHAR(500),
 status ENUM('pending','approved','rejected','cancelled','completed') NOT NULL DEFAULT 'pending',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 reviewed_at DATETIME NULL,
 CONSTRAINT fk_request_donation FOREIGN KEY(donation_id) REFERENCES donations(donation_id),
 CONSTRAINT fk_request_recipient FOREIGN KEY(recipient_id) REFERENCES users(user_id),
 UNIQUE KEY uq_donation_recipient(donation_id,recipient_id)
);

CREATE TABLE food_safety_records (
 safety_id INT AUTO_INCREMENT PRIMARY KEY,
 donation_id INT NOT NULL UNIQUE,
 source_name VARCHAR(180),
 batch_number VARCHAR(100),
 manufacturing_date DATE NULL,
 best_before_date DATE NULL,
 storage_notes VARCHAR(500),
 temperature_c DECIMAL(5,2) NULL,
 packaging_condition ENUM('good','damaged','not_applicable') DEFAULT 'not_applicable',
 checked_by INT NULL,
 checked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_safety_donation FOREIGN KEY(donation_id) REFERENCES donations(donation_id),
 CONSTRAINT fk_safety_user FOREIGN KEY(checked_by) REFERENCES users(user_id)
);

CREATE TABLE collections (
 collection_id INT AUTO_INCREMENT PRIMARY KEY,
 request_id INT NOT NULL UNIQUE,
 scheduled_at DATETIME NULL,
 collected_at DATETIME NULL,
 collection_status ENUM('scheduled','collected','distributed','cancelled') NOT NULL DEFAULT 'scheduled',
 quantity_collected DECIMAL(10,2) NULL,
 distribution_area VARCHAR(150),
 notes VARCHAR(500),
 CONSTRAINT fk_collection_request FOREIGN KEY(request_id) REFERENCES donation_requests(request_id)
);

CREATE TABLE notifications (
 notification_id INT AUTO_INCREMENT PRIMARY KEY,
 user_id INT NOT NULL,
 title VARCHAR(150) NOT NULL,
 message VARCHAR(500) NOT NULL,
 is_read BOOLEAN NOT NULL DEFAULT FALSE,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_notification_user FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE audit_logs (
 log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
 user_id INT NULL,
 action_name VARCHAR(100) NOT NULL,
 table_name VARCHAR(80) NOT NULL,
 record_id INT NULL,
 details VARCHAR(500),
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_audit_user FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

INSERT INTO food_categories(category_name,description) VALUES
('Cooked Meals','Prepared meals intended for prompt collection'),
('Bakery','Bread, buns and bakery items'),
('Fruits & Vegetables','Fresh produce'),
('Packaged Food','Sealed packaged products'),
('Dairy','Dairy products requiring appropriate handling'),
('Other','Other eligible food items');
