import os
import json
import re
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types
from .document_loader import DocumentUnit
from .rag_engine import CourseKnowledgeBase

DEFAULT_MODEL = "gemini-3.1-flash-lite"
FALLBACK_MODELS = ["gemini-3.1-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash-lite"]

_client: Optional[genai.Client] = None

def configure_gemini(api_key: Optional[str] = None) -> bool:
    """Configures the Gemini API client with the given key or GEMINI_API_KEY env var."""
    global _client
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        return False
    try:
        _client = genai.Client(api_key=key)
        return True
    except Exception:
        return False


def get_client(api_key: Optional[str] = None) -> genai.Client:
    """Returns the initialized genai.Client instance."""
    global _client
    if _client is not None:
        return _client
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Gemini API key is not configured. Please enter your key in the sidebar or .env file.")
    _client = genai.Client(api_key=key)
    return _client


def _generate_with_fallback(
    contents: List[Any],
    preferred_model: str = DEFAULT_MODEL,
    temperature: float = 0.3
) -> str:
    """Generates content, gracefully falling back if a model is temporarily unavailable (503)."""
    client = get_client()
    models_to_try = [preferred_model] + [m for m in FALLBACK_MODELS if m != preferred_model]

    last_error = None
    for model_name in models_to_try:
        try:
            config = types.GenerateContentConfig(
                temperature=temperature,
                top_p=0.9,
                top_k=40
            )
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config
            )
            return response.text
        except Exception as e:
            last_error = e
            # If 503 (high demand) or 404, try next fallback
            err_msg = str(e)
            if "503" in err_msg or "404" in err_msg or "UNAVAILABLE" in err_msg:
                continue
            else:
                raise e

    raise last_error or RuntimeError("All model attempts failed.")


def answer_student_question(
    query: str,
    kb: CourseKnowledgeBase,
    attached_images: Optional[List[DocumentUnit]] = None,
    model_name: str = DEFAULT_MODEL
) -> Dict[str, Any]:
    """
    Answers a student's question grounded strictly on the uploaded course materials.
    Includes explicit citations and confidence details.
    """
    context_text, retrieved_units = kb.get_context_for_query(query, top_k=6)
    
    prompt = f"""You are RAG-SLCM, an expert university academic teaching assistant and course tutor.
Answer the student's question based strictly on the provided lecture slides and course documents.

GUIDELINES:
1. Always cite your sources explicitly in square brackets using the source tags provided, e.g., [Lecture1.pdf Slide 4] or [Unit2.pptx Slide 12].
2. Format all mathematical equations, scientific notations, and code clearly using LaTeX ($...$ or $$...$$) or Markdown code blocks.
3. If the answer is partially covered or not found in the lecture materials, state clearly: "Based on the provided slides, this is not directly covered. However, here is standard academic context..."
4. Be structured, pedagogical, and highlight high-yield exam points when relevant.

--- RETRIEVED LECTURE MATERIAL ---
{context_text}
---------------------------------

STUDENT QUESTION:
{query}

Provide a well-structured, clear explanation with bullet points and citations:
"""
    
    contents = []
    if attached_images:
        for unit in attached_images:
            if unit.image:
                contents.append(unit.image)
    contents.append(prompt)

    text_resp = _generate_with_fallback(contents=contents, preferred_model=model_name, temperature=0.3)
    
    citations = [u.identifier for u in retrieved_units]
    return {
        "answer": text_resp,
        "citations": citations,
        "sources": retrieved_units
    }


def generate_exam_paper(
    kb: CourseKnowledgeBase,
    exam_type: str = "End-Semester Examination",
    total_marks: int = 50,
    duration_mins: int = 120,
    difficulty: str = "Moderate",
    course_name: str = "Course Material",
    include_rubric: bool = True,
    course_plan_context: str = "",
    pyq_context: str = "",
    model_name: str = DEFAULT_MODEL
) -> str:
    """
    Generates a full university-grade exam paper following Bloom's Taxonomy.
    If course_plan_context is provided, aligns marks distribution to Course Outcomes (COs).
    If pyq_context is provided, mirrors realistic exam patterns and question types.
    """
    curriculum = kb.get_full_curriculum_text(max_units=60)
    if not curriculum.strip() and not pyq_context.strip():
        return "Error: No course material or PYQs available to generate an exam paper."

    plan_prompt_section = ""
    if course_plan_context.strip():
        plan_prompt_section = f"""
--- OFFICIAL COURSE PLAN & CO WEIGHTAGE ---
{course_plan_context}
------------------------------------------
CRITICAL INSTRUCTION: You MUST strictly distribute the {total_marks} marks according to the Course Outcome (CO) weightages specified above!
Every single question MUST be explicitly tagged with its corresponding Course Outcome, e.g. [Q1(a). CO1 - 5 Marks [Bloom: Understand]].
"""

    pyq_prompt_section = ""
    if pyq_context.strip():
        pyq_prompt_section = f"""
--- PREVIOUS YEAR EXAM QUESTIONS (PYQs) ---
{pyq_context[:6000]}
-------------------------------------------
CRITICAL INSTRUCTION: Analyze the style, depth, and recurring themes in the PYQs above, and ensure the generated paper reflects realistic university-level rigor.
"""

    prompt = f"""You are a senior university professor, accreditation auditor, and chief exam paper setter.
Generate a comprehensive, accredited-standard {exam_type} paper based on the course materials, course plan, and PYQs.

COURSE / SUBJECT: {course_name}
TOTAL MARKS: {total_marks}
DURATION: {duration_mins} Minutes
DIFFICULTY LEVEL: {difficulty}

{plan_prompt_section}
{pyq_prompt_section}

EXAMINATION BLUEPRINT (Adhering to Bloom's Taxonomy & OBE Standards):
- Section A: Short Answer / Recall Questions (Bloom's Level 1-2: Remember, Understand) - 20% of marks
- Section B: Conceptual, Analytical & Explanatory Questions (Bloom's Level 3-4: Apply, Analyze) - 40% of marks
- Section C: Long Comprehensive / Problem Solving / Design / Case Study Questions (Bloom's Level 4-5: Analyze, Evaluate) - 40% of marks

FORMAT REQUIREMENTS:
1. Formal University Header (Subject, Time, Max Marks, General Instructions to Candidates).
2. Clear question numbers, Course Outcome (CO) mapping (e.g. CO1, CO2), Bloom's Taxonomy level, and marks in square brackets like [CO2 | Bloom: Apply | 5 Marks].
3. For Section C, provide internal choice ("Either ... OR ...") where appropriate.
{"4. AT THE END: Provide a detailed 'MODEL ANSWER KEY & MARKING SCHEME' breaking down expected points and mark distribution for each question." if include_rubric else ""}

--- LECTURE MATERIALS & CURRICULUM ---
{curriculum}
-------------------------------------

Generate the formal examination paper now:
"""

    return _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.35)


def generate_strategic_study_plan(
    kb: CourseKnowledgeBase,
    course_plan_summary: str,
    pyq_text: str = "",
    model_name: str = DEFAULT_MODEL
) -> str:
    """
    Generates a High-Yield Strategic Study Guide based on CO Weightage and PYQs.
    """
    curriculum = kb.get_full_curriculum_text(max_units=40)
    
    prompt = f"""You are an elite academic mentor and university topper coach.
Create a 'High-Yield Strategic Study & Revision Roadmap' for students preparing for examinations.

GOAL:
Help students prioritize where to spend their revision hours based on:
1. Course Plan Weightage (% of total marks per Course Outcome / Module).
2. Previous Year Question (PYQ) recurrence frequency.
3. High-yield vs low-yield topics from the lecture slides.

INPUTS:
--- COURSE PLAN & WEIGHTAGE ---
{course_plan_summary}

--- PREVIOUS YEAR EXAM QUESTIONS (PYQs) ---
{pyq_text[:6000]}

--- LECTURE SLIDES OVERVIEW ---
{curriculum[:6000]}

REQUIRED SECTIONS IN YOUR ROADMAP:
1. 🎯 High-Yield Priority Matrix:
   - Tier 1 (Must Master First): Topics with HIGH weightage (>25%) and HIGH PYQ recurrence.
   - Tier 2 (Core Concepts): Topics with Moderate weightage (15-25%) that appear reliably.
   - Tier 3 (Quick Scoring / Formula-only): Low weightage definitions or short-note topics.
2. 📊 Marks Breakdown Table: Course Outcome | Topics | Weightage | Recommended Study Hours | Priority Level.
3. 🔥 Top 5 'Guaranteed PYQ Repeat Questions' and which lecture slides to study them from.
4. ⏰ 7-Day / 3-Day Countdown Study Strategy for maximum score efficiency.

Format in clean, highly readable Markdown with tables, emojis, and callouts:
"""

    return _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.3)


def generate_mcqs(
    kb: CourseKnowledgeBase,
    num_questions: int = 5,
    difficulty: str = "Medium",
    topic_focus: str = "All Topics",
    model_name: str = DEFAULT_MODEL
) -> List[Dict[str, Any]]:
    """
    Generates multiple-choice questions in structured JSON format for interactive quizzes.
    """
    curriculum = kb.get_full_curriculum_text(max_units=50)
    if not curriculum.strip():
        return []

    prompt = f"""You are an academic assessment specialist.
Generate {num_questions} high-quality Multiple Choice Questions (MCQs) based strictly on the uploaded lecture materials.

DIFFICULTY: {difficulty}
TOPIC FOCUS: {topic_focus}

REQUIREMENTS:
1. Each question must test genuine conceptual understanding or problem-solving (avoid trivial trivia).
2. Provide 4 plausible options (A, B, C, D) with distinct distractors.
3. Provide the exact correct answer letter (A, B, C, or D).
4. Provide a detailed explanation explaining why the correct option is right and citing the lecture topic/slide.
5. Return the response strictly as valid, parsable JSON array of objects with NO markdown formatting around the json (no ```json code fences if possible).

JSON Schema:
[
  {{
    "id": 1,
    "question": "Question text here?",
    "options": {{
      "A": "Option text",
      "B": "Option text",
      "C": "Option text",
      "D": "Option text"
    }},
    "correct_option": "B",
    "explanation": "Detailed explanation with reasoning and slide reference.",
    "difficulty": "{difficulty}"
  }}
]

--- LECTURE CONTENT ---
{curriculum}
-----------------------

JSON Output:
"""

    raw = _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.3).strip()

    # Clean any markdown fences
    if raw.startswith("```json"):
        raw = raw[7:]
    elif raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()

    try:
        mcqs = json.loads(raw)
        return mcqs
    except Exception:
        # Fallback regex extraction if raw json had trailing notes
        match = re.search(r"\[\s*\{.*\}\s*\]", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                pass
        return [{
            "id": 1,
            "question": "Sample Question (Generated from Lecture)",
            "options": {"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"},
            "correct_option": "A",
            "explanation": raw[:200],
            "difficulty": difficulty
        }]


def generate_revision_cheat_sheet(
    kb: CourseKnowledgeBase,
    model_name: str = DEFAULT_MODEL
) -> str:
    """Generates a 1-page condensed Pre-Exam Cram & Formula Revision Sheet."""
    curriculum = kb.get_full_curriculum_text(max_units=50)
    if not curriculum.strip():
        return "No course material available."

    prompt = f"""You are an expert tutor creating an ultra-condensed '1-Page Pre-Exam Cram Sheet' for university students.
Distill the key knowledge from the lecture slides into high-yield, quick-revision bullet points.

SECTIONS REQUIRED:
1. 📌 Core Concepts & Golden Definitions (1-2 sentence definitions)
2. 📐 Essential Formulas, Equations & Laws (formatted in LaTeX)
3. ⚠️ Common Exam Pitfalls & Confusing Distinctions (What students usually mix up)
4. 🎯 Top 5 'Guaranteed Exam Questions' and their quick answer frameworks
5. 💡 Mnemonics or Memory Aids for tricky sequences/architectures

--- LECTURE MATERIAL ---
{curriculum}
------------------------

Generate the ultimate Pre-Exam Cram Sheet:
"""

    return _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.3)
