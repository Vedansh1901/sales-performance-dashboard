CREATE TABLE dim_regions (
    region_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    region_name VARCHAR2(50) NOT NULL UNIQUE
);

CREATE TABLE dim_customers (
    customer_id   VARCHAR2(50) PRIMARY KEY,
    customer_name VARCHAR2(150) NOT NULL,
    segment       VARCHAR2(50) NOT NULL
);

CREATE TABLE dim_products (
    product_id   VARCHAR2(50) PRIMARY KEY,
    category     VARCHAR2(100) NOT NULL,
    sub_category VARCHAR2(100) NOT NULL,
    product_name VARCHAR2(300) NOT NULL
);

CREATE TABLE fact_sales (
    sales_id     NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id     VARCHAR2(50) NOT NULL,
    order_date   DATE NOT NULL,
    ship_date    DATE,
    ship_mode    VARCHAR2(50),
    customer_id  VARCHAR2(50) NOT NULL,
    product_id   VARCHAR2(50) NOT NULL,
    region_id    NUMBER NOT NULL,
    city         VARCHAR2(100),
    state        VARCHAR2(100),
    postal_code  VARCHAR2(20),
    sales_amount NUMBER(14, 4) NOT NULL CHECK (sales_amount > 0),
    CONSTRAINT fk_sales_customer FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
    CONSTRAINT fk_sales_product  FOREIGN KEY (product_id)  REFERENCES dim_products(product_id),
    CONSTRAINT fk_sales_region   FOREIGN KEY (region_id)   REFERENCES dim_regions(region_id)
);