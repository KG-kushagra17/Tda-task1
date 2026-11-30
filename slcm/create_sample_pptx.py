import os
from pptx import Presentation
from pptx.util import Inches, Pt

os.makedirs("sample_materials", exist_ok=True)

# 1. Create a sample PPTX presentation
prs = Presentation()
blank_layout = prs.slide_layouts[6] # blank layout

slides_data = [
    {
        "title": "CS101: Introduction to Machine Learning",
        "content": "Instructor: Prof. Turing\nDepartment of Computer Science\nSemester: Fall 2026\nTopics: Supervised vs Unsupervised Learning, Linear Regression, Overfitting."
    },
    {
        "title": "Supervised vs Unsupervised Learning",
        "content": "Supervised Learning: Training data includes input features X and corresponding target labels y.\nExamples: Classification (Spam detection), Regression (House price prediction).\nUnsupervised Learning: Training data has inputs X only, with no target labels. Goal is pattern discovery.\nExamples: K-Means Clustering, PCA (Dimensionality Reduction)."
    },
    {
        "title": "Linear Regression & Cost Function",
        "content": "Hypothesis function: h_theta(x) = theta_0 + theta_1 * x\nCost Function (Mean Squared Error):\nJ(theta) = (1 / 2m) * sum((h_theta(x^(i)) - y^(i))^2)\nGoal: Minimize J(theta) using Gradient Descent.\nUpdate rule: theta_j := theta_j - alpha * (d/d_theta_j) J(theta)"
    },
    {
        "title": "Overfitting and Regularization",
        "content": "High Bias (Underfitting): Model is too simple, fails to capture underlying trend.\nHigh Variance (Overfitting): Model fits training noise, fails to generalize to test data.\nTechniques to prevent overfitting:\n1. Cross-validation (k-fold)\n2. Regularization (L1 Lasso, L2 Ridge)\n3. Pruning / Dropout\n4. Gathering more training data."
    },
    {
        "title": "Deep Learning: Artificial Neural Networks",
        "content": "Perceptron: Computes a weighted sum of inputs plus bias, passed through an activation function.\nFormula: a = sigma(W^T * X + b)\nCommon Activation Functions: Sigmoid, ReLU (f(x) = max(0, x)), Tanh, Softmax.\nBackpropagation: Uses chain rule of calculus to compute gradient of loss function with respect to weights."
    }
]

for s in slides_data:
    slide = prs.slides.add_slide(blank_layout)
    # Add title box
    tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(8.4), Inches(1.2))
    tf = tx_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = s["title"]
    p.font.size = Pt(28)
    p.font.bold = True
    
    # Add content box
    c_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(5.0))
    c_tf = c_box.text_frame
    c_tf.word_wrap = True
    for line in s["content"].split("\n"):
        p2 = c_tf.add_paragraph()
        p2.text = line
        p2.font.size = Pt(16)

prs.save("sample_materials/ML_Lecture_Slides.pptx")
print("Saved sample_materials/ML_Lecture_Slides.pptx")
