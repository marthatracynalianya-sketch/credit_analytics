--top predicted probabilities per loan
USE CreditAnalytics;
SELECT TOP 10
  LoanID, LoanType, EmploymentStatus, Gender,
  approval_probability, predicted_approved
FROM dbo.LoanApprovalPredictions
ORDER BY LoanKey;


--summary by EmploymentStatus
USE CreditAnalytics;
SELECT
  EmploymentStatus,
  COUNT(*) AS LoanCount,
  AVG(approval_probability) AS AvgApprovalProbability
FROM dbo.LoanApprovalPredictions
GROUP BY EmploymentStatus
ORDER BY LoanCount DESC;


--summary by LoanType
USE CreditAnalytics;
SELECT
  LoanType,
  COUNT(*) AS LoanCount,
  AVG(approval_probability) AS AvgApprovalProbability
FROM dbo.LoanApprovalPredictions
GROUP BY LoanType
ORDER BY LoanCount DESC;