# 🎓 RAG-SLCM
**Retrieval-Augmented Generation for Student Learning and Course Management**

An AI-powered academic copilot and assessment engine that allows students and professors to upload lecture slides (.pptx, .pdf) and screenshots/diagrams (.png, .jpg), and dynamically perform:
1. **Slide-Grounded Q&A & Doubt Solving**: Instant answers with precise slide/page citations and mathematical LaTeX notation.
2. **Course Plan & Outcome-Based Education (OBE) Weightage Engine**: Ingests university course plans to extract Course Outcomes (COs) and marks weightage (e.g. CO1 15%, CO2 25%, CO3 30%, CO4 30%), highlighting high-weightage topics.
3. **Previous Year Question (PYQ) Recurrence & Trend Analysis**: Ingests past exam papers, identifies recurring exam themes, and predicts high-yield exam questions.
4. **Strategic High-Yield Study Roadmap**: Recommends where to spend study hours based on the Weightage vs. PYQ Frequency matrix.
5. **CO-Aligned University Exam Paper Generation**: Mid-Semester and End-Semester papers adhering to **Bloom's Taxonomy** and strictly matching the official CO weightage, complete with **Model Answer Keys and Evaluation Rubrics**.
6. **Interactive MCQ Assessment with CO Targeting**: Multiple-choice quizzes with instant grading, explanations, and remedial slide references.
7. **1-Page Pre-Exam Cram Sheet**: High-yield formulas, core definitions, and top exam pitfalls for last-minute revision.
8. **Multi-Modal Screenshot Support**: Attach diagrams or question screenshots directly to ask questions about visual slides.

---

## 🏗️ Architecture

```
slcm/
├── app.py                      # Main Streamlit web application
├── rag_slcm/
│   ├── __init__.py
│   ├── document_loader.py      # PDF, PPTX, and Image parser
│   ├── rag_engine.py           # Slide-aware chunking & BM25 hybrid retriever
│   └── generators.py           # Gemini 2.5 / 1.5 Flash grounded prompt engine
├── sample_materials/           # Ready-to-use sample slides and diagrams
│   ├── ML_Lecture_Slides.pptx
│   └── neural_network_diagram.png
├── .env.example                # Example environment file
└── requirements.txt
```

---

## ⚡ Quick Start

### 1. Activate Environment & Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Gemini API Key
Obtain a free API key from [Google AI Studio](https://aistudio.google.com/). You can either:
- Create a `.env` file:
  ```bash
  cp .env.example .env
  # Add your GEMINI_API_KEY inside .env
  ```
- Or enter it directly in the application sidebar at runtime.

### 3. Run the Application
```bash
.venv/bin/streamlit run app.py
```

Open your browser at `http://localhost:8501`.

---

## 🌟 Key Differentiating Features
- **Accredited Bloom's Taxonomy Blueprint**: Generates questions categorized by cognitive complexity (Remember, Understand, Apply, Analyze, Evaluate) rather than simple text extraction.
- **Marking Scheme & Answer Rubric**: Produces step-by-step marking guidelines for professors and self-studying students.
- **Multimodal Visual Support**: Understands both textual slides and visual screenshots/diagrams.
- **Slide-Level Grounding**: Every answer points to the specific slide number or page (e.g. `[ML_Lecture_Slides.pptx [Slide 3]]`).
