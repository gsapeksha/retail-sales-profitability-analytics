-- ============================================================================
-- Script      : SQL/01_create_database.sql
-- Phase       : Phase 3 - MySQL Database Setup
-- Project     : Retail Sales, Revenue & Profitability Analytics
-- Purpose     : Create the retail_analytics database safely with full UTF-8
--               (utf8mb4) support without dropping or overwriting existing data.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS retail_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE retail_analytics;

-- Verify active database and character set settings
SELECT DATABASE() AS active_database;
SHOW VARIABLES LIKE 'character_set_database';
SHOW VARIABLES LIKE 'collation_database';
