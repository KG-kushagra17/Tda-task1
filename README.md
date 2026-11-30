# 📜 RAG-SLCM: Bibliotheca
**Retrieval-Augmented Generation for Student Learning and Course Management**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tda-slcm-group2.streamlit.app/)
[![Powered by Gemini](https://img.shields.io/badge/AI-Google%20Gemini%20API%20(Free%20Tier)-blue)](https://aistudio.google.com/)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-green)](https://python.org)

An intelligent, curriculum-grounded academic copilot and assessment engine. RAG-SLCM transforms static lecture materials (PPTX, PDF, screenshots) and official university courseware into an interactive, outcome-based study and examination environment.

🌐 **Live Web Application**: [https://tda-slcm-group2.streamlit.app/](https://tda-slcm-group2.streamlit.app/)

---

## 👥 Contributors

- **Vrishan** — [@vrishan6](https://github.com/vrishan6)
- **Kushagra** — [@kg-kushagra17](https://github.com/kg-kushagra17)

---

## ☀️ Important Note: Use in Light Mode

> [!IMPORTANT]
> **Please use the application in Light Mode for optimal visual aesthetics and maximum text readability.**
>
> The custom **Old School Academic Library & Vintage Parchment** theme is tailored specifically for light backgrounds. If your browser or Streamlit defaults to dark mode, the rich paper grain and ink typography are best experienced by switching to Light Mode:
>
> 1. Click the **Three Dots menu (`⋮`)** in the top-right corner of the web page (right next to the GitHub / Deploy icon).
> 2. Select **Settings**.
> 3. Under **Theme**, choose **Light**.

---

## 🔑 How to Set Up Your Gemini API Key

RAG-SLCM uses the **Google Gemini Free-Tier API** (`gemini-3.1-flash-lite` / `gemini-3.8-flash`), providing fast responses (~0.8s) with no cost.

### Step 1: Get Your Free API Key
1. Go to [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account.
3. Click **"Get API key"** and copy your generated key.

### Step 2: Provide the Key (Choose Any Option)

#### Option A: Directly in the Web App Sidebar (Simplest)
- Paste your key directly into the **"Gemini API Key (Free Tier)"** password input in the left sidebar. The key remains active for your current session.

#### Option B: For Streamlit Community Cloud Deployments
If you are deploying your own instance on Streamlit Cloud:
1. Open your app dashboard on [share.streamlit.io](https://share.streamlit.io).
2. Click **App Settings** (or the three dots `⋮` $\rightarrow$ **Settings**).
3. Navigate to the **Secrets** tab.
4. Add your API key in TOML format:
   ```toml
   GEMINI_API_KEY = "your_gemini_api_key_here"
   ```
5. Click **Save**. The application will automatically detect and authenticate with it.

#### Option C: For Local Development (`.env` file)
Create a `.env` file in the root directory:
```bash
cp .env.example .env
```
Inside `.env`, add:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

---

## 🌟 Key Capabilities & Unique Innovations

| Feature | Technical Implementation | Academic Value |
| :--- | :--- | :--- |
| **1. Slide-Grounded Q&A** | Ingestion of `.pptx`, `.pdf`, `.docx`, `.txt`, and `.png/.jpg` screenshots with slide-aware BM25 retrieval. | Answers student doubts with exact slide references (e.g. `[Slide 3]`) and LaTeX formulas ($...$). |
| **2. Course Plan & CO Weightage Engine** | Outcome-Based Education (OBE) parsing. Extracts Course Outcomes (`CO1`..`CO5`), Bloom levels, and percentage marks weightage. | Highlights high-weightage topics so students know where to spend revision time. |
| **3. PYQ Recurrence & Trend Analysis** | Correlates past university exam papers with syllabus topics. | Detects repeating derivation patterns and predicts top 'Hot Exam Questions'. |
| **4. Bloom's Taxonomy Exam Paper Generator** | Generates Mid-Sem and End-Sem papers strictly aligned with the Course Plan's CO weightage. | Categorizes questions into Sections A (Recall 20%), B (Analytical 40%), and C (Problem Solving 40%) with an **auto-generated Model Marking Scheme & Rubric**. |
| **5. Diagnostic MCQ Assessment** | Formulates conceptual MCQs with distinct distractors. Supports Course Outcome targeting. | Instant grading, detailed explanations, and remedial slide pointers for wrong answers. |
| **6. 1-Page Pre-Exam Cram Sheet** | High-density semantic synthesis. | Generates a 1-page condensed revision sheet containing Golden Definitions, Formulas, and Common Pitfalls. |
| **7. Multimodal Diagram Reasoning** | Native Gemini Vision integration. | Allows students to attach screenshots of complex architecture diagrams and flowcharts. |

---

## 🏗️ Repository Architecture

```
slcm/
├── app.py                      # Main Streamlit web application & interface
├── requirements.txt            # Python dependencies (google-genai, streamlit, etc.)
├── .env.example                # Example environment variable file
├── README.md                   # Project documentation
├── assets/
│   └── parchment_bg.jpg        # Vintage crumpled parchment texture
├── rag_slcm/
│   ├── __init__.py
│   ├── document_loader.py      # Multi-format document parser (PDF, PPTX, DOCX, TXT, Images)
│   ├── rag_engine.py           # Slide-aware chunking & BM25 hybrid ranking
│   ├── course_plan.py          # OBE Course Outcome & PYQ trend analyzer
│   ├── generators.py           # Grounded QA, Bloom's Exam, and MCQ prompt engines
│   └── theme.py                # Vintage academic library theme & CSS injection
├── sample_materials/           # Pre-packaged sample files for immediate testing
│   ├── ML_Lecture_Slides.pptx
│   ├── Course_Plan_ML.txt
│   ├── Previous_Year_Questions_ML.txt
│   └── neural_network_diagram.png
└── generate_report_docx.py     # Script to generate comprehensive defense report (.docx)
```

---

## ⚡ Local Setup & Execution

### 1. Clone & Set Up Virtual Environment
```bash
git clone https://github.com/kg-kushagra17/tda-task1.git
cd tda-task1/slcm
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Application
```bash
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

---

## 📁 Sample Materials for Testing
The repository includes ready-to-test academic files in the `sample_materials/` folder:
- `ML_Lecture_Slides.pptx` — 5-slide deck on Linear Regression, Overfitting, and Neural Networks.
- `Course_Plan_ML.txt` — Course plan with CO1–CO4 marks weightage.
- `Previous_Year_Questions_ML.txt` — 3-year compilation of past university exam questions.
- `neural_network_diagram.png` — Architecture diagram for visual multimodal QA testing.
