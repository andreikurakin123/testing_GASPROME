CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dds;

CREATE TABLE IF NOT EXISTS stg.posts (
    user_id INT,
    post_id INT,
    title TEXT,
    body TEXT,
    load_dt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

CREATE TABLE IF NOT EXISTS dds.hub_user (
    hub_user_hk VARCHAR(32) PRIMARY KEY, 
    user_id INT NOT NULL,               
    load_dt TIMESTAMP NOT NULL,
    record_source VARCHAR(50) NOT NULL
);

-- Хаб 
CREATE TABLE IF NOT EXISTS dds.hub_post (
    hub_post_hk VARCHAR(32) PRIMARY KEY, 
    post_id INT NOT NULL,                
    load_dt TIMESTAMP NOT NULL,
    record_source VARCHAR(50) NOT NULL
);

-- Линк 
CREATE TABLE IF NOT EXISTS dds.link_user_post (
    link_user_post_hk VARCHAR(32) PRIMARY KEY,
    hub_user_hk VARCHAR(32) NOT NULL,
    hub_post_hk VARCHAR(32) NOT NULL,
    load_dt TIMESTAMP NOT NULL,
    record_source VARCHAR(50) NOT NULL
);

-- Сателлит 
CREATE TABLE IF NOT EXISTS dds.sat_post (
    hub_post_hk VARCHAR(32) NOT NULL,
    hash_diff VARCHAR(32) NOT NULL,     
    title TEXT,
    body TEXT,
    load_dt TIMESTAMP NOT NULL,
    record_source VARCHAR(50) NOT NULL,
    PRIMARY KEY (hub_post_hk, load_dt)   
);