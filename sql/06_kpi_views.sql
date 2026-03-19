-- KPI / metrics layer (views for business reporting)
-- Run after fact and dimensions are populated.

USE CreditAnalytics;
GO

IF SCHEMA_ID('kpi') IS NULL EXEC('CREATE SCHEMA kpi');
GO

-- Approval rate overall and by segment
CREATE OR ALTER VIEW kpi.ApprovalRates AS
SELECT
    'Overall' AS Segment,
    NULL AS SegmentValue,
    COUNT(*) AS TotalLoans,
    SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) AS ApprovedLoans,
    CAST(
        100.0 * SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)
        AS DECIMAL(5,2)
    ) AS ApprovalRatePct
FROM fact.Loans f
UNION ALL
SELECT
    'EmploymentStatus' AS Segment,
    m.EmploymentStatus AS SegmentValue,
    COUNT(*) AS TotalLoans,
    SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) AS ApprovedLoans,
    CAST(
        100.0 * SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)
        AS DECIMAL(5,2)
    ) AS ApprovalRatePct
FROM fact.Loans f
JOIN dim.Member m ON m.MemberKey = f.MemberKey
GROUP BY m.EmploymentStatus
UNION ALL
SELECT
    'LoanType' AS Segment,
    lt.LoanType AS SegmentValue,
    COUNT(*) AS TotalLoans,
    SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) AS ApprovedLoans,
    CAST(
        100.0 * SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)
        AS DECIMAL(5,2)
    ) AS ApprovalRatePct
FROM fact.Loans f
JOIN dim.LoanType lt ON lt.LoanTypeKey = f.LoanTypeKey
GROUP BY lt.LoanType;
GO

-- Loan volume and average amount by month
CREATE OR ALTER VIEW kpi.LoanVolumeByMonth AS
SELECT
    d.Year,
    d.Month,
    d.MonthName,
    COUNT(*) AS LoanCount,
    SUM(f.LoanAmount) AS TotalAmount,
    AVG(f.LoanAmount) AS AvgAmount,
    SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) AS ApprovedCount
FROM fact.Loans f
JOIN dim.[Date] d ON d.DateKey = f.DateKey
GROUP BY d.Year, d.Month, d.MonthName
GO

-- Member-level summary (deposit vs loan behavior)
CREATE OR ALTER VIEW kpi.MemberSummary AS
SELECT
    m.MemNo,
    m.EmploymentStatus,
    m.DepositAmount,
    m.Age,
    m.Gender,
    COUNT(f.LoanKey) AS LoanCount,
    SUM(f.LoanAmount) AS TotalBorrowed,
    SUM(CASE WHEN f.ApprovedFlag = 1 THEN 1 ELSE 0 END) AS ApprovedCount
FROM dim.Member m
LEFT JOIN fact.Loans f ON f.MemberKey = m.MemberKey AND m.IsCurrent = 1
WHERE m.IsCurrent = 1
GROUP BY m.MemNo, m.EmploymentStatus, m.DepositAmount, m.Age, m.Gender;
GO
