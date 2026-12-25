-- MySQL 8 schema. Grain: one order_items row per cleaned invoice line.
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (customer_id INT PRIMARY KEY);
CREATE TABLE products (stock_code VARCHAR(20) PRIMARY KEY, description VARCHAR(255) NOT NULL);
CREATE TABLE orders (
  invoice_no VARCHAR(10) PRIMARY KEY,
  customer_id INT NULL,               -- NULL = unidentified, never an invented ID
  order_date DATETIME NOT NULL,       -- earliest line timestamp
  country VARCHAR(60) NOT NULL,
  is_cancelled BOOLEAN NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
  INDEX idx_orders_date (order_date),
  INDEX idx_orders_customer (customer_id, order_date),
  INDEX idx_orders_country (country));
CREATE TABLE order_items (
  item_id INT AUTO_INCREMENT PRIMARY KEY,
  invoice_no VARCHAR(10) NOT NULL,
  stock_code VARCHAR(20) NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10,3) NOT NULL,
  line_value DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (invoice_no) REFERENCES orders(invoice_no),
  FOREIGN KEY (stock_code) REFERENCES products(stock_code),
  INDEX idx_items_invoice (invoice_no),
  INDEX idx_items_product (stock_code));
