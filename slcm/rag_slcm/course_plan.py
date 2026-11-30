import os
import json
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from .generators import _generate_with_fallback, DEFAULT_MODEL

@dataclass
class CourseOutcome:
    code: str  # e.g., "CO1", "CO2"
    description: str
    weightage: str  # e.g., "25%", "15 Marks"
    bloom_level: str  # e.g., "Apply / Analyze"
    associated_topics: List[str] = field(default_factory=list)

@dataclass
class CoursePlanData:
    course_name: str
    total_marks: int
    cos: List[CourseOutcome]
    high_weightage_summary: str
    raw_text: str

def parse_course_plan(plan_text: str, model_name: str = DEFAULT_MODEL) -> CoursePlanData:
    """
    Uses Gemini to extract Course Outcomes (COs), weightage breakdown, and mapped topics from course plan text.
    """
    if not plan_text.strip():
        return CoursePlanData(
            course_name="General Course",
            total_marks=100,
            cos=[],
            high_weightage_summary="No course plan provided.",
            raw_text=""
        )

    prompt = f"""You are an expert Academic Dean and Accreditation Specialist (NBA / ABET / OBE).
Analyze the following Course Plan / Syllabus document and extract the structured Course Outcomes (COs) and their weightage.

REQUIREMENTS:
1. Identify Course Name / Code.
2. Identify all Course Outcomes (e.g., CO1, CO2, CO3, CO4, CO5).
3. Extract the weightage (marks or percentage) allocated to each CO if specified (or infer based on hours/credits).
4. Identify the Bloom's Taxonomy cognitive level (e.g., Remember, Understand, Apply, Analyze, Evaluate).
5. Extract the key syllabus topics associated with each CO.
6. Provide an executive summary of which COs are HIGH WEIGHTAGE, MEDIUM, or LOW.
7. Return strictly valid JSON with no markdown formatting.

JSON Schema:
{{
  "course_name": "Course Title",
  "total_marks": 100,
  "cos": [
    {{
      "code": "CO1",
      "description": "Brief description of outcome",
      "weightage": "20%",
      "bloom_level": "Understand",
      "associated_topics": ["Topic 1", "Topic 2"]
    }}
  ],
  "high_weightage_summary": "Detailed strategic advice on which topics carry the most marks..."
}}

--- COURSE PLAN DOCUMENT ---
{plan_text[:12000]}
----------------------------

JSON Output:
"""

    raw = _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.2).strip()

    # Clean markdown code fences if present
    if raw.startswith("```json"):
        raw = raw[7:]
    elif raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()

    try:
        data = json.loads(raw)
    except Exception:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except Exception:
                data = {}
        else:
            data = {}

    cos_list = []
    for co_dict in data.get("cos", []):
        cos_list.append(
            CourseOutcome(
                code=co_dict.get("code", "CO"),
                description=co_dict.get("description", "Outcome description"),
                weightage=str(co_dict.get("weightage", "N/A")),
                bloom_level=co_dict.get("bloom_level", "Understand"),
                associated_topics=co_dict.get("associated_topics", [])
            )
        )

    return CoursePlanData(
        course_name=data.get("course_name", "Curriculum Course"),
        total_marks=data.get("total_marks", 100),
        cos=cos_list,
        high_weightage_summary=data.get("high_weightage_summary", "Analyzed course outcomes and syllabus weightage."),
        raw_text=plan_text
    )


def analyze_pyqs_and_trends(
    pyq_text: str,
    course_plan_summary: str = "",
    model_name: str = DEFAULT_MODEL
) -> Dict[str, Any]:
    """
    Analyzes Previous Year Questions (PYQs), extracts recurring patterns, and correlates with Course Outcomes.
    """
    if not pyq_text.strip():
        return {
            "recurring_topics": [],
            "predicted_hot_questions": [],
            "analysis_report": "No PYQ material provided."
        }

    prompt = f"""You are a senior university examination analyst and university ranker tutor.
Analyze the following Previous Year Questions (PYQs) and correlate them with the Course Plan to identify examination trends.

TASK:
1. Identify recurring patterns: Which specific concepts, derivations, numericals, or diagrams appear repeatedly across multiple years?
2. Group the PYQs by their frequency (Very High Frequency / Guaranteed, Moderate Frequency, Low Frequency).
3. Map which Course Outcomes (COs) are targeted most heavily in past papers.
4. Predict the Top 5 to 7 'Hot / High-Yield Examination Questions' likely to appear in the upcoming exams.
5. Provide actionable exam preparation advice for students.

COURSE PLAN CONTEXT (if available):
{course_plan_summary}

--- PREVIOUS YEAR QUESTIONS (PYQs) ---
{pyq_text[:12000]}
--------------------------------------

Format the output cleanly in Markdown with tables, bullet points, and highlighted advice:
"""

    report = _generate_with_fallback(contents=[prompt], preferred_model=model_name, temperature=0.3)
    return {
        "analysis_report": report,
        "raw_text": pyq_text
    }
