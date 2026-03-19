-- OLTP: Staging layer (normalized, write-optimized)
-- Run after 01_create_database.sql

USE CreditAnalytics;
GO

-- Staging: raw load from CSV (mirrors source)
IF OBJECT_ID('stg.Loans', 'U') IS NOT NULL DROP TABLE stg.Loans;
IF OBJECT_ID('stg.Customers', 'U') IS NOT NULL DROP TABLE stg.Customers;
IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
GO

CREATE TABLE stg.Loans (
    LoanID               VARCHAR(10) NOT NULL,
    MemNo                VARCHAR(10) NOT NULL,
    LoanAmount           DECIMAL(12,2) NOT NULL,
    LoanStatus           VARCHAR(20) NOT NULL,
    LoanType             VARCHAR(50) NOT NULL,
    DateRequested        DATE NOT NULL,
    InterestRate         DECIMAL(5,2) NOT NULL,
    RepaymentPeriodMonths INT NOT NULL,
    LoadedAt             DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT PK_stg_Loans PRIMARY KEY (LoanID)
);

CREATE TABLE stg.Customers (
    MemberID        INT NOT NULL,
    FirstName       VARCHAR(100) NOT NULL,
    LastName        VARCHAR(100) NOT NULL,
    EmploymentStatus VARCHAR(50) NOT NULL,
    Occupation     VARCHAR(100) NOT NULL,
    MemNo           VARCHAR(10) NOT NULL,
    DepositAmount   DECIMAL(12,2) NOT NULL,
    DateOfDeposit   DATE NOT NULL,
    Gender          VARCHAR(20) NOT NULL,
    Age             INT NOT NULL,
    LoadedAt        DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT PK_stg_Customers PRIMARY KEY (MemberID),
    CONSTRAINT UQ_stg_Customers_MemNo UNIQUE (MemNo)
);
GO
