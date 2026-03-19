-- Credit Analytics - Create database (run once)
-- Instance: ERICOH\SQLEXPRESS

IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'CreditAnalytics')
BEGIN
    CREATE DATABASE CreditAnalytics;
END
GO

USE CreditAnalytics;
GO
