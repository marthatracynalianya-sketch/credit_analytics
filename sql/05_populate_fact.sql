-- Populate fact.Loans from staging, joining to dimensions
-- Run after 04_populate_dimensions.sql

USE CreditAnalytics;
GO

INSERT INTO fact.Loans (LoanID, DateKey, MemberKey, LoanTypeKey, LoanAmount, InterestRate, RepaymentPeriodMonths, LoanStatus, ApprovedFlag)
SELECT
    l.LoanID,
    d.DateKey,
    m.MemberKey,
    lt.LoanTypeKey,
    l.LoanAmount,
    l.InterestRate,
    l.RepaymentPeriodMonths,
    l.LoanStatus,
    CASE WHEN l.LoanStatus = 'Approved' THEN 1 ELSE 0 END AS ApprovedFlag
FROM stg.Loans l
JOIN dim.[Date] d ON d.[Date] = l.DateRequested
JOIN dim.Member m ON m.MemNo = l.MemNo AND m.IsCurrent = 1
JOIN dim.LoanType lt ON lt.LoanType = l.LoanType
WHERE NOT EXISTS (SELECT 1 FROM fact.Loans f WHERE f.LoanID = l.LoanID);
GO
