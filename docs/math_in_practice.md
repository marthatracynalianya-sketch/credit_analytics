# Mathematics in Practice: Credit Approval Model

This document links the **theory** (calculus, linear algebra, probability, optimization) to the **implementation** in this project.

---

## 1. Probability: Logistic Regression as a Probabilistic Model

- **Concept:** The outcome is binary (Approved / Not approved). We model the **probability** of approval given features: \( P(Y=1 \mid X) \).
- **Logistic function:**  
  \( p = \sigma(z) = \frac{1}{1 + e^{-z}} \)  
  where \( z = \beta_0 + \beta_1 x_1 + \cdots + \beta_p x_p \). This keeps \( p \in (0, 1) \).
- **In the project:** `sklearn.linear_model.LogisticRegression` outputs **probabilities** via `predict_proba()`. The decision threshold (e.g. 0.5) converts probability to class; changing the threshold trades off precision/recall (business decision).

---

## 2. Optimization: Maximum Likelihood and Gradient Descent

- **Concept:** Fitting the model = choosing \( \beta \) to **maximize the likelihood** of the observed data (or equivalently minimize the **negative log-likelihood**).
- **Cross-entropy loss:**  
  \( L(\beta) = -\sum_i \bigl[ y_i \log p_i + (1-y_i) \log(1-p_i) \bigr] \).  
  Minimizing \( L \) is a **convex optimization** problem.
- **Gradient descent:** \( \beta \leftarrow \beta - \eta \nabla L(\beta) \).  
  In practice, `LogisticRegression` in scikit-learn uses more efficient solvers (e.g. L-BFGS), which still rely on **calculus** (gradients) and **optimization**.
- **In the project:** The `train.py` pipeline minimizes this loss internally; we use cross-validation to assess generalization.

---

## 3. Linear Algebra: Matrix Formulation

- **Design matrix:** \( X \in \mathbb{R}^{n \times p} \) (samples × features). Each row is one loan application; columns are numeric and one-hot encoded categoricals.
- **Vector of coefficients:** \( \beta \in \mathbb{R}^p \).  
  **Linear predictor:** \( z = X \beta \) (matrix-vector product).  
  **Probabilities:** \( p = \sigma(X \beta) \).
- **Matrix transformations:** Before fitting, we apply **StandardScaler**: \( x_j \mapsto (x_j - \mu_j) / \sigma_j \). This is an **affine transformation** per feature; in matrix terms we are centering and scaling columns of \( X \).
- **In the project:** `StandardScaler` in the pipeline performs this transformation; the model then fits on the transformed \( X \). Coefficients are in the scaled space; SHAP or coefficient plots help interpret.

---

## 4. Calculus: Gradients and the Logistic Derivative

- **Sigmoid derivative:** \( \frac{d\sigma}{dz} = \sigma(z)(1 - \sigma(z)) \).  
  Used in the gradient of the log-likelihood with respect to \( \beta \).
- **Gradient of the loss:** \( \nabla_\beta L = X^T (p - y) \) (vector of dimension \( p \)).  
  This is the basis for gradient-based optimization (e.g. gradient descent or L-BFGS).
- **In the project:** We do not implement the gradient by hand; scikit-learn’s solver does. The point is that the **same calculus** underlies the training step.

---

## 5. Summary Table

| Topic            | Role in this project                                      |
|------------------|------------------------------------------------------------|
| **Probability**  | \( P(\text{Approved} \mid X) \); calibration; thresholds  |
| **Optimization** | Minimize cross-entropy; solvers (L-BFGS / gradient-based) |
| **Linear algebra** | \( X \beta \); StandardScaler; design matrix              |
| **Calculus**     | Gradients; derivative of sigmoid; \( \nabla L \)          |
| **Matrix transform** | Standardization; optional PCA as linear transform    |

These foundations (from an economics/statistics degree) are **operationalized** in code: pipelines, cross-validation, and MLflow runs.
