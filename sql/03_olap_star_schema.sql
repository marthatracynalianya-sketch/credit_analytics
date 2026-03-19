-- OLAP: Star schema (read-optimized for analytics)
-- Dimensions + Fact. SCD Type 2 on dim_member.

USE CreditAnalytics;
GO

IF SCHEMA_ID('dim') IS NULL EXEC('CREATE SCHEMA dim');
IF SCHEMA_ID('fact') IS NULL EXEC('CREATE SCHEMA fact');
GO

-- Dim Date (from loan request dates + deposit dates)
-- Important: fact.Loans has foreign keys to dimensions, so we must drop fact first.
-- This makes the script safe to re-run for a "fresh" rebuild.

-- Fact Loans
IF OBJECT_ID('fact.Loans', 'U') IS NOT NULL DROP TABLE fact.Loans;

-- Dim Date
IF OBJECT_ID('dim.Date', 'U') IS NOT NULL DROP TABLE dim.[Date];
CREATE TABLE dim.[Date] (
    DateKey    INT NOT NULL PRIMARY KEY,
    [Date]     DATE NOT NULL,
    Year       SMALLINT NOT NULL,
    Month      TINYINT NOT NULL,
    Quarter    TINYINT NOT NULL,
    MonthName  VARCHAR(20) NOT NULL
);

-- Dim Loan Type
IF OBJECT_ID('dim.LoanType', 'U') IS NOT NULL DROP TABLE dim.LoanType;
CREATE TABLE dim.LoanType (
    LoanTypeKey  INT IDENTITY(1,1) PRIMARY KEY,
    LoanType     VARCHAR(50) NOT NULL UNIQUE
);

-- Dim Member (SCD Type 2: effective from/to)
IF OBJECT_ID('dim.Member', 'U') IS NOT NULL DROP TABLE dim.Member;
CREATE TABLE dim.Member (
    MemberKey       INT IDENTITY(1,1) PRIMARY KEY,
    MemNo           VARCHAR(10) NOT NULL,
    MemberID        INT NOT NULL,
    FirstName       VARCHAR(100) NOT NULL,
    LastName        VARCHAR(100) NOT NULL,
    EmploymentStatus VARCHAR(50) NOT NULL,
    Occupation     VARCHAR(100) NOT NULL,
    DepositAmount   DECIMAL(12,2) NOT NULL,
    Gender          VARCHAR(20) NOT NULL,
    Age             INT NOT NULL,
    EffectiveFrom   DATE NOT NULL,
    EffectiveTo     DATE NULL,
    IsCurrent       BIT NOT NULL DEFAULT 1,
    CONSTRAINT UQ_dim_Member_MemNo_Effective UNIQUE (MemNo, EffectiveFrom)
);

-- Fact Loans
CREATE TABLE fact.Loans (
    LoanKey              INT IDENTITY(1,1) PRIMARY KEY,
    LoanID               VARCHAR(10) NOT NULL,
    DateKey              INT NOT NULL REFERENCES dim.[Date](DateKey),
    MemberKey            INT NOT NULL REFERENCES dim.Member(MemberKey),
    LoanTypeKey          INT NOT NULL REFERENCES dim.LoanType(LoanTypeKey),
    LoanAmount           DECIMAL(12,2) NOT NULL,
    InterestRate         DECIMAL(5,2) NOT NULL,
    RepaymentPeriodMonths INT NOT NULL,
    LoanStatus           VARCHAR(20) NOT NULL,
    ApprovedFlag         BIT NOT NULL,
    CONSTRAINT FK_fact_Loans_Date FOREIGN KEY (DateKey) REFERENCES dim.[Date](DateKey),
    CONSTRAINT FK_fact_Loans_Member FOREIGN KEY (MemberKey) REFERENCES dim.Member(MemberKey),
    CONSTRAINT FK_fact_Loans_LoanType FOREIGN KEY (LoanTypeKey) REFERENCES dim.LoanType(LoanTypeKey)
);
GO
