DROP TABLE IF EXISTS users;


CREATE TABLE users(
    user_id INT(11) NOT NULL AUTO_INCREMENT,
    username VARCHAR(300) NOT NULL DEFAULT '',
    first_name VARCHAR(300) NOT NULL DEFAULT '',
    last_name VARCHAR(300) NOT NULL DEFAULT '',
    email VARCHAR(300) NOT NULL DEFAULT '',
    hashed_password VARCHAR(500) NOT NULL DEFAULT '',
    phone VARCHAR(20) NOT NULL DEFAULT '',
    country VARCHAR(500) NOT NULL DEFAULT '',
    city VARCHAR(500) NOT NULL DEFAULT '',
    joining_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    is_registered BOOLEAN NOT NULL DEFAULT FALSE,
    deleted BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (user_id),
    UNIQUE KEY uq_username (username),
    UNIQUE KEY uq_email (email)
);


DROP TABLE IF EXISTS items;

CREATE TABLE items(
    item_id INT(11) NOT NULL AUTO_INCREMENT,
    item_name VARCHAR(300) NOT NULL,
    price FLOAT NOT NULL,
    stock_quantity INT(11) NOT NULL DEFAULT 0,
    PRIMARY KEY (item_id)
);


INSERT INTO items (item_name, price, stock_quantity) VALUES
('Wireless Bluetooth Headphones', 79.99, 45),
('Smartphone Stand', 15.99, 120),
('USB-C Charging Cable', 12.49, 200),
('Laptop Backpack', 49.99, 35),
('Mechanical Keyboard', 89.99, 28),
('Wireless Mouse', 29.99, 67),
('Portable Power Bank', 34.99, 55),
('Coffee Mug Set', 24.99, 80),
('Desk Lamp', 39.99, 42),
('Water Bottle', 18.99, 150),
('Sunglasses', 59.99, 30),
('Yoga Mat', 32.99, 25),
('Basketball', 27.99, 18),
('Running Shoes', 89.99, 12),
('Fitness Tracker Watch', 129.99, 0);


DROP TABLE IF EXISTS orders;

CREATE TABLE orders(
    order_id INT(11) NOT NULL AUTO_INCREMENT,
    user_id INT(11) NOT NULL,
    order_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    shipping_address VARCHAR(500) NOT NULL DEFAULT '',
    total_price FLOAT NOT NULL DEFAULT 0.0,
    status VARCHAR(10) NOT NULL DEFAULT 'TEMP',
    PRIMARY KEY (order_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);


DROP TABLE IF EXISTS order_items;

CREATE TABLE order_items(
    id INT(11) NOT NULL AUTO_INCREMENT,
    order_id INT(11) NOT NULL,
    item_id INT(11) NOT NULL,
    quantity INT(11) NOT NULL DEFAULT 1,
    PRIMARY KEY (id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items(item_id)
);


DROP TABLE IF EXISTS customer_favourite_item;

CREATE TABLE customer_favourite_item(
    id INT(11) NOT NULL AUTO_INCREMENT,
    customer_id INT(11) NOT NULL,
    item_id INT(11) NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (customer_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items(item_id),
    UNIQUE KEY uq_customer_item (customer_id, item_id)
);


DROP TABLE IF EXISTS chat_sessions;

CREATE TABLE chat_sessions(
    session_id VARCHAR(50) NOT NULL,
    user_id INT(11) NOT NULL,
    message_count INT(11) NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (session_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
 