-- Script to add ON DELETE CASCADE to orders table foreign key
-- This allows automatic deletion of orders when a user is deleted

-- First, we need to drop the existing foreign key
-- MySQL auto-generates FK names, so we need to find it first
SET @constraint_name = (
    SELECT CONSTRAINT_NAME 
    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
    WHERE TABLE_SCHEMA = 'user_db' 
    AND TABLE_NAME = 'orders' 
    AND COLUMN_NAME = 'user_id' 
    AND REFERENCED_TABLE_NAME = 'users'
);

-- Drop the existing foreign key using a prepared statement
SET @sql = CONCAT('ALTER TABLE orders DROP FOREIGN KEY ', @constraint_name);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Add the foreign key back with ON DELETE CASCADE
ALTER TABLE orders 
ADD CONSTRAINT fk_orders_user_id 
FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE;
