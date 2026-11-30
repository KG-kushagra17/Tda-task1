import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    """Sets background color of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tc_pr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets padding/margins inside a table cell (values in twips, 1/20 of a pt)."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tc_pr.append(tc_mar)

def add_callout_box(doc, title, text, bg_color="F1F5F9", border_color="1E3A8A"):
    """Adds a stylish callout box for Evaluator Q&A."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)

    # Set left border thick
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/>'
        f'<w:left w:val="single" w:sz="36" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tc_pr.append(borders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    run_t = p.add_run(f"Q: {title}\n")
    run_t.bold = True
    run_t.font.size = Pt(11)
    run_t.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    run_body = p.add_run(f"Evaluator-Ready Answer:\n{text}")
    run_body.font.size = Pt(10)
    run_body.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def build_defense_doc(output_path="RAG_SLCM_Project_Defense_Report.docx"):
    doc = Document()

    # Set standard 1-inch margins
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1)
        s.bottom_margin = Inches(1)
        s.left_margin = Inches(1)
        s.right_margin = Inches(1)

    # --- TITLE & HEADER ---
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(2)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = title_p.add_run("RAG-SLCM: Project Defense & Technical Architecture Report")
    run_title.font.name = "Calibri"
    run_title.font.size = Pt(22)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_after = Pt(16)
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = sub_p.add_run("Retrieval-Augmented Generation for Student Learning and Course Management\nComprehensive Architectural Design, Algorithmic Analysis, and Viva Defense Guide")
    run_sub.font.name = "Calibri"
    run_sub.font.size = Pt(12)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    doc.add_paragraph("—" * 55).alignment = WD_ALIGN_PARAGRAPH.CENTER

    # --- SECTION 1: EXECUTIVE SUMMARY ---
    h1 = doc.add_heading("1. Executive Summary & Problem Formulation", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_paragraph(
        "RAG-SLCM (Retrieval-Augmented Generation for Student Learning and Course Management) "
        "is an intelligent academic copilot engineered specifically for university curricula, lecture materials, "
        "and pedagogical assessment. While generic Large Language Models (LLMs) and conventional PDF chatbots "
        "excel at answering generalized queries, they fail critically in academic learning environments due to hallucination, "
        "lack of source grounding, inability to respect slide boundaries, and failure to support structured academic assessments."
    )
    doc.add_paragraph(
        "The primary goal of RAG-SLCM is to bridge the gap between static lecture files (PDFs, PPTXs, diagrams) and interactive, "
        "curriculum-grounded learning. The system allows students and instructors to upload lecture decks and screenshots to dynamically:\n"
        "• Answer complex student doubts with strict slide-level citations and LaTeX mathematical rendering.\n"
        "• Automatically generate formal Mid-Semester and End-Semester examination papers compliant with Bloom's Taxonomy.\n"
        "• Formulate interactive Multiple-Choice Questions (MCQs) with diagnostic distractors and remedial slide pointers.\n"
        "• Produce 1-page condensed Pre-Exam Cram Sheets for rapid revision."
    )

    # --- SECTION 2: WHY STANDARD RAG FAILS ---
    h1 = doc.add_heading("2. Motivation: Why Standard RAG Architectures Fail on Lectures", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_paragraph(
        "When defending this project before an evaluation committee, the fundamental justification rests on the "
        "limitations of generic RAG systems when applied to academic courseware:"
    )

    limitations = [
        ("1. Slide Boundary Fracture: ", "Standard RAG frameworks segment text using fixed character windows (e.g., 500 characters with 50-character overlap). On presentation slides, this cuts mathematical formulas, bulleted lists, and conceptual units in half, destroying semantic integrity."),
        ("2. Multimodal & Diagrammatic Density: ", "Unlike linear textbooks, lecture slides heavily rely on architectural diagrams, state machines, flowcharts, and equations. Pure text embedding models treat diagrams as empty space, ignoring visual concepts."),
        ("3. Passive Retrieval vs. Pedagogical Assessment: ", "Traditional chatbots only provide answers to direct prompts. University workflows require active assessment: evaluating student comprehension, diagnosing knowledge gaps, and generating accredited examination papers complete with marking schemes.")
    ]
    for bold_prefix, text in limitations:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r_bold = p.add_run(bold_prefix)
        r_bold.bold = True
        r_bold.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        p.add_run(text)

    # --- SECTION 3: SYSTEM ARCHITECTURE & DATA FLOW ---
    h1 = doc.add_heading("3. End-to-End System Architecture", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_paragraph(
        "RAG-SLCM implements a modular 4-tier pipeline designed for low latency, zero storage bloat, and high grounding accuracy:"
    )

    # Architecture table
    arch_table = doc.add_table(rows=5, cols=3)
    arch_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    arch_table.autofit = False

    headers = ["Layer", "Technologies", "Responsibilities"]
    for i, h in enumerate(headers):
        cell = arch_table.cell(0, i)
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    layer_data = [
        ("1. Ingestion Layer", "pypdf, python-pptx, Pillow (PIL)", "Extracts slides atomically, preserving titles, bullet points, speaker notes, tables, and images."),
        ("2. Representation & Retrieval", "Custom BM25 Indexer with Title Boosting", "Slide-level tokenization, TF-IDF calculation, term saturation, and title weight multiplier."),
        ("3. Reasoning & Generation", "Google GenAI SDK (gemini-3.1-flash-lite)", "Grounded QA with citation forcing, Bloom's Taxonomy generation, and fault-tolerant fallbacks."),
        ("4. User Presentation", "Streamlit, Custom CSS, LaTeX (KaTeX)", "Tabbed interactive web application with real-time quiz grading, chat history, and markdown exports.")
    ]

    for row_idx, (col0, col1, col2) in enumerate(layer_data, start=1):
        for col_idx, text in enumerate([col0, col1, col2]):
            cell = arch_table.cell(row_idx, col_idx)
            set_cell_background(cell, "F8FAFC" if row_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(text)
            r.font.size = Pt(9.5)
            if col_idx == 0:
                r.bold = True

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # --- SECTION 4: ALGORITHMIC BREAKDOWN ---
    h1 = doc.add_heading("4. In-Depth Algorithmic Breakdown", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_heading("A. Atomic Slide-Aware Segmentation", level=2)
    doc.add_paragraph(
        "Instead of treating lecture slides as continuous text streams, RAG-SLCM models each slide as a discrete "
        "DocumentUnit object containing: source filename, unit type (slide, pdf_page, image), unit number, slide title, "
        "full text content, speaker notes, and optional image bitmaps. This preserves the semantic boundary of each presentation slide."
    )

    doc.add_heading("B. Optimized BM25 Retrieval Algorithm with Title Weighting", level=2)
    doc.add_paragraph(
        "For academic courses rich in acronyms (e.g., SGD, ReLU, PCA, SVM) and mathematical notation, "
        "standard dense embeddings frequently suffer from semantic drift. RAG-SLCM implements an in-memory BM25 "
        "probabilistic relevance model tuned with title boosting:"
    )

    doc.add_paragraph(
        "Score(D, Q) = Σ [ IDF(q) · ( f(q, D) · (k1 + 1) ) / ( f(q, D) + k1 · (1 - b + b · (|D| / avgdl)) ) ] · Boost(q, Title)\n\n"
        "Where:\n"
        "• f(q, D) is the term frequency of query word q within slide D.\n"
        "• |D| / avgdl normalizes for slide text length against average slide length across the presentation.\n"
        "• k1 = 1.5 regulates term frequency saturation.\n"
        "• b = 0.75 controls the degree of document length penalization.\n"
        "• Boost(q, Title) = 1.5x: A 50% score boost is awarded when the term appears in the slide title.\n"
        "• Inverse Document Frequency: IDF(q) = ln( 1 + (N - DF(q) + 0.5) / (DF(q) + 0.5) )"
    )

    doc.add_heading("C. Grounding & Anti-Hallucination Guardrails", level=2)
    doc.add_paragraph(
        "Hallucination mitigation is enforced through three rigorous design constraints:\n"
        "1. Citation Enforcement: The model is forced to cite exact source identifiers in brackets (e.g., [Unit1.pptx [Slide 4]]).\n"
        "2. Strict Negative Constraint: If a query concept is absent from the uploaded slides, the prompt explicitly forbids making up information, requiring the model to state the absence.\n"
        "3. Mathematical Formatting: Prompts enforce LaTeX notation for clean, unambiguous scientific rendering."
    )

    doc.add_heading("D. Fault-Tolerant Model Routing on Gemini Free Tier", level=2)
    doc.add_paragraph(
        "To ensure uninterrupted performance on Gemini's Free Tier without rate limit failures, "
        "we engineered a fault-tolerant model wrapper (_generate_with_fallback). The primary engine defaults to "
        "gemini-3.1-flash-lite (high free quota, 0.8s latency). If peak traffic returns a 503 UNAVAILABLE or 404 error, "
        "the wrapper intercepts the exception and seamlessly falls back to alternate models (gemini-3.8-flash, gemini-3.5-flash-lite) "
        "without dropping the user's active session."
    )

    # --- SECTION 5: CORE FUNCTIONAL MODULES ---
    h1 = doc.add_heading("5. Core Functional Modules & Academic Capabilities", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    modules = [
        ("1. Grounded Doubt Solver & Multimodal Q&A", "Students can ask questions in natural language and attach screenshots of diagrams or slides. The system returns answers strictly grounded in the slides, complete with expandable source citations and step-by-step mathematical reasoning."),
        ("2. Course Plan & Outcome-Based Education (OBE) Weightage Engine", "Parses official university Course Plans / Syllabi to extract Course Outcomes (CO1..CO5), Bloom's Taxonomy cognitive levels, and percentage/marks weightage distributions. Enables students to prioritize high-weightage modules and instructors to ensure syllabus compliance."),
        ("3. Previous Year Question (PYQ) Trend & Recurrence Analyzer", "Correlates historical examination papers (PYQs) with the course curriculum to detect recurring derivation patterns, frequent problem types, and predicted hot exam questions likely to appear in upcoming exams."),
        ("4. Bloom's Taxonomy & CO-Aligned Exam Paper Generator", "Automatically generates university-grade Mid-Semester and End-Semester papers. If a Course Plan is uploaded, marks are partitioned strictly according to the specified CO weightages, and every question is tagged with [CO | Bloom Level | Marks]. It also incorporates PYQ depth and compiles a complete Model Marking Scheme and Rubric for faculty."),
        ("5. Interactive MCQ Assessment & Gap Diagnostics", "Synthesizes diagnostic Multiple-Choice Questions formatted with plausible distractors, allowing students to filter questions by specific Course Outcomes (e.g. CO3 Overfitting). Students take the quiz interactively in the browser, receive instant grading, and are provided with remedial slide references."),
        ("6. High-Yield Strategic Study Roadmap & Cram Sheet", "Generates an optimal study timetable directing limited revision hours to the highest-scoring topics based on the CO weightage vs PYQ recurrence matrix.")
    ]

    for title, desc in modules:
        doc.add_heading(title, level=2)
        doc.add_paragraph(desc)

    # --- SECTION 6: VIVA DEFENSE & EVALUATOR Q&A ---
    h1 = doc.add_heading("6. Anticipated Evaluator Questions & Comprehensive Defense", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_paragraph(
        "Below are the critical technical, conceptual, and architectural questions typically posed by university project evaluators, along with authoritative model answers:"
    )

    qa_list = [
        (
            "Why did you build a custom slide-aware parser instead of using standard character/token chunkers like LangChain's RecursiveCharacterTextSplitter?",
            "Standard token splitters segment text purely by character count. In academic presentations, slide boundaries represent fundamental semantic boundaries: Slide 3 may contain the 'Cost Function' while Slide 4 explains 'Gradient Descent'. Arbitrary token splitting cuts equations and bullet points in half, destroying context. Our custom parser respects atomic slide boundaries, capturing slide titles, shapes, tables, and speaker notes, enabling exact slide citations like [Slide 3]."
        ),
        (
            "Why did you choose BM25 retrieval over a dense vector database like ChromaDB with sentence embeddings?",
            "Academic coursework is dense with specialized terminology, abbreviations (e.g., ReLU, MSE, PCA, SGD), and variable names (theta_0, W^T). Dense embeddings frequently suffer from semantic drift where specialized acronyms get mapped to generalized clusters. BM25 offers exact keyword and acronym matching with term frequency saturation. Furthermore, because Gemini Flash models feature a 1M-token context window, BM25 delivers sub-millisecond retrieval without the memory and disk overhead of local vector databases."
        ),
        (
            "How does your architecture handle multimodal content such as diagrams, screenshots, and visual slides?",
            "Many technical slides contain minimal text and rely primarily on architectural diagrams or flowcharts. In RAG-SLCM, users can upload or attach screenshots (.png, .jpg). These images are processed using PIL and passed directly into Gemini's native multimodal vision encoder. The model analyzes both visual node connections in the screenshot and the textual slide context simultaneously."
        ),
        (
            "How do you mathematically guarantee that your system prevents hallucinations in generated exam papers and student answers?",
            "We employ three layers of grounding guardrails: First, Retrieval Constraint: retrieved slide units are injected into prompt blocks with strict demarcations. Second, Citation Forcing: every factual assertion must be mapped to an explicit slide identifier. Third, Negative Constraint Prompting: the system prompt explicitly commands the model to state if a concept is not covered in the slides, preventing confabulation."
        ),
        (
            "What differentiates your Exam Paper Generator from asking ChatGPT to 'generate a question paper'?",
            "Generic LLM prompts produce unstructured, arbitrary questions. RAG-SLCM's exam generator enforces academic accreditation standards: it implements Bloom's Revised Taxonomy, distributing marks into Section A (Lower-order recall, 20%), Section B (Mid-order conceptual analysis, 40%), and Section C (Higher-order problem solving with internal choice, 40%). Crucially, it also synthesizes a formal Model Marking Scheme and Evaluation Rubric for faculty."
        ),
        (
            "How did you optimize RAG-SLCM to run reliably on the Gemini Free Tier without hitting rate limits or 503 errors?",
            "We engineered the system around gemini-3.1-flash-lite, which features minimal latency (~0.8s) and high free-tier allowances. Additionally, we implemented an automated exception-catching fallback loop: if high traffic causes a 503 UNAVAILABLE or 404 response on one model, the pipeline automatically routes the request to alternate models seamlessly."
        )
    ]

    for q, a in qa_list:
        add_callout_box(doc, q, a)

    # --- SECTION 7: FUTURE SCOPE ---
    h1 = doc.add_heading("7. Future Scope & Roadmap", level=1)
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(6)
    for r in h1.runs:
        r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    doc.add_paragraph(
        "1. Side-by-Side Visual PDF Bounding Box Viewer: Highlighting exact bounding boxes on PDF canvases.\n"
        "2. Automated LMS Integration: Direct export of quizzes and exam papers to Moodle and Canvas.\n"
        "3. Personalized Spaced-Repetition: Exporting generated flashcards to Anki (.apkg format) based on diagnostic MCQ errors.\n"
        "4. Audio Lecture Recaps: Converting slide decks into two-speaker conversational podcast overviews."
    )

    doc.save(output_path)
    print(f"Report successfully written to {output_path}")

if __name__ == "__main__":
    build_defense_doc()
