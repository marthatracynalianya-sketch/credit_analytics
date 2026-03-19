-- Populate dimension tables (date, loan type, member SCD2)
-- Run after 03_olap_star_schema.sql. Assumes stg.Loans and stg.Customers are loaded.

USE CreditAnalytics;
GO

-- Dim Date: all distinct dates from staging
INSERT INTO dim.[Date] (DateKey, [Date], Year, Month, Quarter, MonthName)
SELECT DISTINCT
    CONVERT(INT, FORMAT(d, 'yyyyMMdd')) AS DateKey,
    d AS [Date],
    YEAR(d) AS Year,
    MONTH(d) AS Month,
    DATEPART(QUARTER, d) AS Quarter,
    DATENAME(MONTH, d) AS MonthName
FROM (
    SELECT DateRequested AS d FROM stg.Loans
    UNION
    SELECT DateOfDeposit FROM stg.Customers
) AS u
WHERE NOT EXISTS (SELECT 1 FROM dim.[Date] dim WHERE dim.DateKey = CONVERT(INT, FORMAT(u.d, 'yyyyMMdd')));
GO

-- Dim Loan Type
INSERT INTO dim.LoanType (LoanType)
SELECT DISTINCT LoanType FROM stg.Loans
WHERE NOT EXISTS (SELECT 1 FROM dim.LoanType lt WHERE lt.LoanType = stg.Loans.LoanType);
GO

-- Dim Member (SCD2: one current row per member; EffectiveFrom = min date we have, EffectiveTo = NULL, IsCurrent = 1)
INSERT INTO dim.Member (MemNo, MemberID, FirstName, LastName, EmploymentStatus, Occupation, DepositAmount, Gender, Age, EffectiveFrom, EffectiveTo, IsCurrent)
SELECT
    c.MemNo,
    c.MemberID,
    c.FirstName,
    c.LastName,
    c.EmploymentStatus,
    c.Occupation,
    c.DepositAmount,
    c.Gender,
    c.Age,
    c.DateOfDeposit AS EffectiveFrom,
    NULL AS EffectiveTo,
    1 AS IsCurrent
FROM stg.Customers c
WHERE NOT EXISTS (
    SELECT 1 FROM dim.Member m
    WHERE m.MemNo = c.MemNo AND m.IsCurrent = 1
);
GO
