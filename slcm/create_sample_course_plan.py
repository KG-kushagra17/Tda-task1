import os

os.makedirs("sample_materials", exist_ok=True)

# 1. Sample Course Plan with Course Outcomes and Weightage
course_plan_content = """COURSE PLAN: CS401 - Machine Learning & Neural Networks
Academic Year: 2026-2027 | Department of Computer Science & Engineering
Total Credits: 4 | Total Examination Marks: 100 Marks (End-Sem: 50 Marks, Mid-Sem: 30 Marks, Internal: 20 Marks)

COURSE OUTCOMES (COs) & EXAMINATION WEIGHTAGE BLUEPRINT:
---------------------------------------------------------------------------------------------------------------------
CO Code | Course Outcome Statement                                              | Cognitive Level | Weightage (Marks / %)
---------------------------------------------------------------------------------------------------------------------
CO1     | Understand foundational concepts of Supervised vs Unsupervised ML       | Understand (L2) | 15% (15 Marks)
CO2     | Formulate and optimize Linear & Logistic Regression models via GD       | Apply (L3)      | 25% (25 Marks)
CO3     | Diagnose model Overfitting vs Underfitting and implement Regularization | Analyze (L4)    | 30% (30 Marks - HIGH)
CO4     | Design Multilayer Artificial Neural Networks and derive Backpropagation | Evaluate (L5)   | 30% (30 Marks - HIGH)
---------------------------------------------------------------------------------------------------------------------

DETAILED SYLLABUS BY UNIT:
Unit 1 (CO1): Introduction to Learning Problems, Training vs Testing, Bias vs Variance overview, Applications.
Unit 2 (CO2): Linear Regression, Hypothesis, Mean Squared Error (MSE) Cost Function, Batch vs Stochastic Gradient Descent.
Unit 3 (CO3): High Bias vs High Variance, Learning Curves, Overfitting mitigation, L1 (Lasso) vs L2 (Ridge) Regularization, Cross-Validation.
Unit 4 (CO4): Perceptron, Multilayer Perceptrons, Activation Functions (Sigmoid, ReLU, Tanh), Loss functions, Mathematical derivation of Backpropagation via Chain Rule.
"""

with open("sample_materials/Course_Plan_ML.txt", "w") as f:
    f.write(course_plan_content)

# 2. Sample Previous Year Questions (PYQs)
pyqs_content = """PREVIOUS YEAR EXAMINATION QUESTIONS (PYQs COMPILATION)
Subject: CS401 Machine Learning | Years: 2023, 2024, 2025

--- YEAR 2023 END-SEMESTER EXAM ---
Q1. (a) Differentiate between Supervised and Unsupervised Learning with two real-world examples each. [5 Marks] [CO1]
Q2. (a) Derive the Gradient Descent weight update equation for Univariate Linear Regression minimizing Mean Squared Error. [10 Marks] [CO2]
Q3. (a) Explain the problem of Overfitting. How does L2 (Ridge) Regularization penalize large weight coefficients? [10 Marks] [CO3]
Q4. (a) Sketch a 3-layer Neural Network architecture. Write the mathematical formulation of the forward pass using ReLU activation. [10 Marks] [CO4]

--- YEAR 2024 END-SEMESTER EXAM ---
Q1. Define Underfitting and Overfitting in terms of Bias and Variance. Sketch the expected learning curves. [5 Marks] [CO3]
Q2. Explain the role of the learning rate alpha in Gradient Descent. What happens if alpha is chosen too large or too small? [5 Marks] [CO2]
Q3. Compare L1 (Lasso) and L2 (Ridge) regularization. Why does L1 regularization lead to sparse feature weights? [10 Marks] [CO3]
Q4. Derive the backpropagation gradient calculation for a single hidden layer perceptron using the chain rule of calculus. [15 Marks] [CO4]

--- YEAR 2025 MID-SEMESTER EXAM ---
Q1. What is the difference between Batch Gradient Descent and Stochastic Gradient Descent? [5 Marks] [CO2]
Q2. Why is ReLU preferred over the Sigmoid activation function in deep networks? Mention the vanishing gradient problem. [5 Marks] [CO4]
Q3. Explain how K-fold cross validation helps in detecting high variance models. [5 Marks] [CO3]
"""

with open("sample_materials/Previous_Year_Questions_ML.txt", "w") as f:
    f.write(pyqs_content)

print("Created sample_materials/Course_Plan_ML.txt and sample_materials/Previous_Year_Questions_ML.txt")
