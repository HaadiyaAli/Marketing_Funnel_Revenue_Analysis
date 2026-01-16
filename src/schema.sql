-- PART 1: CLEAR THE OLD TABLES
-- We use CASCADE CONSTRAINTS to break the links so they delete without errors
DROP TABLE orders CASCADE CONSTRAINTS;
DROP TABLE events CASCADE CONSTRAINTS;
DROP TABLE sessions CASCADE CONSTRAINTS;
DROP TABLE customers CASCADE CONSTRAINTS;

-- PART 2: REBUILD THE EMPTY CONTAINERS
-- 1. Customers
CREATE TABLE customers (
    customer_id NUMBER PRIMARY KEY,
    age NUMBER,
    country VARCHAR2(50),
    marketing_opt_in NUMBER(1) CHECK (marketing_opt_in IN (0, 1)), 
    signup_date DATE
);

-- 2. Sessions
CREATE TABLE sessions (
    session_id VARCHAR2(100) PRIMARY KEY,
    customer_id NUMBER,
    source VARCHAR2(50), 
    device VARCHAR2(50),
    start_time TIMESTAMP,
    CONSTRAINT fk_cust_sessions FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 3. Events
CREATE TABLE events (
    event_id VARCHAR2(100) PRIMARY KEY,
    session_id VARCHAR2(100),
    event_timestamp TIMESTAMP, 
    event_type VARCHAR2(50), 
    product_id NUMBER,
    qty NUMBER,
    amount_usd NUMBER(10, 2), 
    CONSTRAINT fk_session_events FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

-- 4. Orders
CREATE TABLE orders (
    order_id NUMBER PRIMARY KEY,
    customer_id NUMBER,
    order_time TIMESTAMP,
    payment_method VARCHAR2(50),
    discount_pct NUMBER(5, 2),
    subtotal_usd NUMBER(10, 2),
    total_usd NUMBER(10, 2), 
    source VARCHAR2(50),
    CONSTRAINT fk_cust_order FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);