import os
import streamlit as st
from dotenv import load_dotenv

# Load local environment variables if available
load_dotenv()

from rag_slcm.document_loader import load_uploaded_file, DocumentUnit
from rag_slcm.rag_engine import CourseKnowledgeBase
from rag_slcm.course_plan import parse_course_plan, analyze_pyqs_and_trends, CoursePlanData
from rag_slcm.theme import get_old_school_library_css
from rag_slcm.generators import (
    configure_gemini,
    answer_student_question,
    generate_exam_paper,
    generate_mcqs,
    generate_revision_cheat_sheet,
    generate_strategic_study_plan,
    DEFAULT_MODEL
)

st.set_page_config(
    page_title="RAG-SLCM | Curricular Intelligence & Exam Copilot",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "kb" not in st.session_state:
    st.session_state.kb = CourseKnowledgeBase()
if "uploaded_filenames" not in st.session_state:
    st.session_state.uploaded_filenames = set()
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "generated_exam" not in st.session_state:
    st.session_state.generated_exam = None
if "generated_mcqs" not in st.session_state:
    st.session_state.generated_mcqs = []
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "user_quiz_answers" not in st.session_state:
    st.session_state.user_quiz_answers = {}
if "cheat_sheet" not in st.session_state:
    st.session_state.cheat_sheet = None

# Course Plan and PYQ State
if "course_plan_data" not in st.session_state:
    st.session_state.course_plan_data = None
if "pyq_text" not in st.session_state:
    st.session_state.pyq_text = ""
if "pyq_filename" not in st.session_state:
    st.session_state.pyq_filename = ""
if "pyq_analysis" not in st.session_state:
    st.session_state.pyq_analysis = None
if "strategic_study_plan" not in st.session_state:
    st.session_state.strategic_study_plan = None

# Inject Old School Library & Crumpled Parchment Theme
st.markdown(get_old_school_library_css("assets/parchment_bg.jpg"), unsafe_allow_html=True)

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.image("https://img.icons8.com/ios-filled/160/B48A3C/book-stack.png", width=65)
    st.markdown("### SCHOLAR'S SANCTUM")
    st.caption("Curricular Archive & Reasoning Control")
    
    # 1. API Key Input
    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API Key (Free Tier):",
        value=env_key,
        type="password",
        help="Free key from Google AI Studio: https://aistudio.google.com/"
    )
    
    model_choice = st.selectbox(
        "Gemini Model:",
        options=["gemini-3.1-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash-lite"],
        index=0,
        help="gemini-3.1-flash-lite is recommended for free tier (fast, reliable, high quota)."
    )

    is_configured = False
    if api_key:
        is_configured = configure_gemini(api_key)
        if is_configured:
            st.success("API Key configured.")
    else:
        st.warning("Please provide your Gemini API key.")

    st.markdown("---")
    
    # 2. File Uploaders
    st.markdown("#### Lecture Materials")
    uploaded_lecture_files = st.file_uploader(
        "Upload Slides (.pptx), Notes (.pdf), Diagrams (.png/.jpg):",
        type=["pdf", "pptx", "png", "jpg", "jpeg", "webp", "txt", "docx"],
        accept_multiple_files=True,
        key="uploader_lectures"
    )

    if uploaded_lecture_files:
        new_count = 0
        for uf in uploaded_lecture_files:
            if uf.name not in st.session_state.uploaded_filenames:
                try:
                    units = load_uploaded_file(uf)
                    st.session_state.kb.add_units(units)
                    st.session_state.uploaded_filenames.add(uf.name)
                    new_count += 1
                except Exception as e:
                    st.error(f"Error loading {uf.name}: {e}")
        if new_count > 0:
            st.toast(f"Indexed {new_count} lecture file(s) into repository.")

    st.markdown("#### Course Plan (OBE)")
    course_plan_file = st.file_uploader(
        "Upload Course Plan with Outcomes & Weightage:",
        type=["pdf", "txt", "docx", "md"],
        key="uploader_course_plan",
        help="Syllabus specifying Course Outcomes (CO1..CO5) and marks weightage."
    )

    if course_plan_file and is_configured:
        if st.session_state.course_plan_data is None or course_plan_file.name != getattr(st.session_state.course_plan_data, "filename", ""):
            with st.spinner("Analyzing Course Outcomes and weightage distribution..."):
                try:
                    units = load_uploaded_file(course_plan_file)
                    combined_text = "\n\n".join([u.text_content for u in units])
                    parsed_plan = parse_course_plan(combined_text, model_name=model_choice)
                    parsed_plan.filename = course_plan_file.name
                    st.session_state.course_plan_data = parsed_plan
                    st.toast(f"Identified {len(parsed_plan.cos)} Course Outcomes.")
                except Exception as e:
                    st.error(f"Failed to parse course plan: {e}")

    st.markdown("#### Previous Year Questions")
    pyq_file = st.file_uploader(
        "Upload Past Examination Papers:",
        type=["pdf", "txt", "docx", "md"],
        key="uploader_pyqs",
        help="Past Mid-Semester or End-Semester examination papers."
    )

    if pyq_file and pyq_file.name != st.session_state.pyq_filename:
        try:
            units = load_uploaded_file(pyq_file)
            st.session_state.pyq_text = "\n\n".join([u.text_content for u in units])
            st.session_state.pyq_filename = pyq_file.name
            st.session_state.pyq_analysis = None
            st.toast(f"Loaded questions from {pyq_file.name}.")
        except Exception as e:
            st.error(f"Failed to load PYQs: {e}")

    st.markdown("---")
    
    # Status Summary
    total_units = len(st.session_state.kb.units)
    has_plan = st.session_state.course_plan_data is not None
    has_pyqs = bool(st.session_state.pyq_text.strip())

    st.markdown("**Repository Status:**")
    st.markdown(f"• Slides & Notes: `{total_units} unit(s)`")
    st.markdown(f"• Course Plan (COs): {'`Configured`' if has_plan else '`Not Loaded`'}")
    st.markdown(f"• Past Papers (PYQs): {'`Configured`' if has_pyqs else '`Not Loaded`'}")

    if total_units > 0 or has_plan or has_pyqs:
        if st.button("Clear Knowledge Base"):
            st.session_state.kb.clear()
            st.session_state.uploaded_filenames.clear()
            st.session_state.chat_messages.clear()
            st.session_state.generated_exam = None
            st.session_state.generated_mcqs = []
            st.session_state.cheat_sheet = None
            st.session_state.course_plan_data = None
            st.session_state.pyq_text = ""
            st.session_state.pyq_analysis = None
            st.session_state.strategic_study_plan = None
            st.rerun()


# --- MAIN INTERFACE HEADER ---
st.markdown("""
<div class="library-title">BIBLIOTHECA RAG-SLCM</div>
<div class="library-subtitle">Curricular Intelligence & Examination Repository</div>
<div class="ornament-rule">— Outcome-Based Education & Course Management —</div>
""", unsafe_allow_html=True)

# Navigation Tabs (Scholar's Folios)
tab_chat, tab_plan, tab_exam, tab_quiz, tab_cheat = st.tabs([
    "Scriptorium & Q&A",
    "Curriculum & PYQ Analysis",
    "Examination Generator",
    "Diagnostic Assessment",
    "Pre-Exam Cram Sheet"
])


# ==========================================================
# TAB 1: GROUNDED Q&A & DOUBT SOLVER
# ==========================================================
with tab_chat:
    st.subheader("Query Course Materials")
    st.caption("Answers are grounded directly in your uploaded lecture materials with slide citations.")

    # Display chat history
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "citations" in msg and msg["citations"]:
                with st.expander("Source Slide References"):
                    for c in msg["citations"]:
                        st.markdown(f"• `{c}`")
            if "attached_image" in msg and msg["attached_image"]:
                st.image(msg["attached_image"], caption="Attached Query Diagram", width=300)

    # Question screenshot attachment
    col_attach, col_input = st.columns([1, 4])
    with col_attach:
        question_image = st.file_uploader(
            "Attach screenshot (optional):",
            type=["png", "jpg", "jpeg"],
            key="chat_img_uploader",
            label_visibility="collapsed"
        )
        if question_image:
            st.caption(f"Attached file: {question_image.name}")

    prompt = st.chat_input("Ask a question about your lecture slides or formulas...")

    if prompt:
        if not is_configured:
            st.error("Please enter your Gemini API Key in the sidebar first.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload lecture slides or notes in the sidebar.")
        else:
            attached_units = []
            img_preview = None
            if question_image:
                from rag_slcm.document_loader import extract_from_image
                attached_units = extract_from_image(question_image.getvalue(), question_image.name)
                img_preview = question_image.getvalue()

            user_msg = {"role": "user", "content": prompt}
            if img_preview:
                user_msg["attached_image"] = img_preview
            st.session_state.chat_messages.append(user_msg)
            
            with st.chat_message("user"):
                st.markdown(prompt)
                if img_preview:
                    st.image(img_preview, caption="Attached Query Diagram", width=300)

            with st.chat_message("assistant"):
                with st.spinner("Searching lecture materials and grounding context..."):
                    try:
                        res = answer_student_question(
                            query=prompt,
                            kb=st.session_state.kb,
                            attached_images=attached_units,
                            model_name=model_choice
                        )
                        answer = res["answer"]
                        citations = res["citations"]
                        
                        st.markdown(answer)
                        if citations:
                            with st.expander("Source Slide References"):
                                for c in citations:
                                    st.markdown(f"• `{c}`")

                        st.session_state.chat_messages.append({
                            "role": "assistant",
                            "content": answer,
                            "citations": citations
                        })
                    except Exception as e:
                        st.error(f"Error generating answer: {e}")


# ==========================================================
# TAB 2: STRATEGIC PREP & COURSE PLAN (WEIGHTAGE & PYQs)
# ==========================================================
with tab_plan:
    st.subheader("Curriculum Weightage & Previous Year Question Analysis")
    st.caption("Analyze Course Outcomes (COs) and recurring examination patterns.")

    if not has_plan and not has_pyqs:
        st.info(
            "Upload a Course Plan or Previous Year Questions in the sidebar to review outcome weightages, topic priorities, and past trends. Sample files are available in sample_materials/."
        )
    else:
        # SECTION A: COURSE PLAN & CO BREAKDOWN
        if has_plan:
            cp: CoursePlanData = st.session_state.course_plan_data
            st.markdown(f"### Course: **{cp.course_name}**")
            
            if cp.cos:
                st.markdown("#### Course Outcomes & Weightage Blueprint")
                cols = st.columns(len(cp.cos))
                for idx, co in enumerate(cp.cos):
                    with cols[idx]:
                        weight_str = co.weightage.lower()
                        badge_class = "co-badge-norm"
                        if any(w in weight_str for w in ["30", "35", "40", "high"]):
                            badge_class = "co-badge-high"
                        elif any(w in weight_str for w in ["20", "25", "med"]):
                            badge_class = "co-badge-med"

                        st.markdown(f"""
                        <div class="metric-card">
                            <span class="{badge_class}">{co.code} • {co.weightage}</span>
                            <div style="font-weight: 600; margin-top: 6px; font-size: 0.95rem;">{co.bloom_level}</div>
                            <div style="font-size: 0.82rem; color: #475569; margin-top: 4px;">{co.description}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        if co.associated_topics:
                            with st.expander(f"{co.code} Topics"):
                                for t in co.associated_topics:
                                    st.write(f"• {t}")

            if cp.high_weightage_summary:
                st.info(f"Accreditation & Weightage Summary: {cp.high_weightage_summary}")

        st.markdown("---")

        # SECTION B: PYQ TREND ANALYSIS & PREDICTIONS
        if has_pyqs:
            st.markdown("### Previous Year Question Pattern Analysis")
            
            if st.button("Run PYQ Trend Analysis"):
                if not is_configured:
                    st.error("Please configure your Gemini API Key in the sidebar.")
                else:
                    with st.spinner("Correlating past papers with curriculum to identify repeat patterns..."):
                        plan_summary = ""
                        if has_plan:
                            plan_summary = "\n".join([f"{c.code} ({c.weightage}): {c.description}" for c in st.session_state.course_plan_data.cos])
                        
                        analysis = analyze_pyqs_and_trends(
                            pyq_text=st.session_state.pyq_text,
                            course_plan_summary=plan_summary,
                            model_name=model_choice
                        )
                        st.session_state.pyq_analysis = analysis

            if st.session_state.pyq_analysis:
                st.markdown(st.session_state.pyq_analysis["analysis_report"])

        st.markdown("---")

        # SECTION C: HIGH-YIELD STRATEGIC STUDY ROADMAP
        st.markdown("### Strategic Revision Roadmap")
        st.caption("Generates a prioritized study timetable directing revision hours to the highest-scoring topics.")

        if st.button("Generate Strategic Revision Plan"):
            if not is_configured:
                st.error("Please configure your Gemini API Key in the sidebar.")
            else:
                with st.spinner("Synthesizing weightages, past questions, and lecture topics into a study roadmap..."):
                    plan_summary = ""
                    if has_plan:
                        plan_summary = "\n".join([f"{c.code} ({c.weightage}): {c.description}" for c in st.session_state.course_plan_data.cos])
                    
                    roadmap = generate_strategic_study_plan(
                        kb=st.session_state.kb,
                        course_plan_summary=plan_summary,
                        pyq_text=st.session_state.pyq_text,
                        model_name=model_choice
                    )
                    st.session_state.strategic_study_plan = roadmap

        if st.session_state.strategic_study_plan:
            st.markdown(st.session_state.strategic_study_plan)


# ==========================================================
# TAB 3: EXAM PAPER GENERATOR (MID-SEM & END-SEM)
# ==========================================================
with tab_exam:
    st.subheader("Examination Paper Generator")
    st.caption("Generates Bloom's Taxonomy-aligned examination papers with Course Outcome (CO) weightage allocation.")

    col1, col2, col3 = st.columns(3)
    with col1:
        exam_type = st.selectbox(
            "Examination Type:",
            ["End-Semester Examination", "Mid-Semester Examination", "Class Test / Internal Assessment"]
        )
        total_marks = st.select_slider(
            "Total Maximum Marks:",
            options=[20, 30, 40, 50, 60, 75, 100],
            value=50
        )
    with col2:
        duration_mins = st.selectbox(
            "Duration (Minutes):",
            [45, 60, 90, 120, 180],
            index=3
        )
        difficulty = st.selectbox(
            "Difficulty Distribution:",
            ["Balanced (Standard University)", "Rigorous / Analytical", "Foundational / Conceptual"]
        )
    with col3:
        course_name = st.text_input("Course Code / Title:", value=getattr(st.session_state.course_plan_data, "course_name", "Machine Learning"))
        include_rubric = st.checkbox("Include Model Answers & Marking Scheme", value=True)

    # OBE Alignment Controls
    c_obe1, c_obe2 = st.columns(2)
    with c_obe1:
        use_co_weightage = st.checkbox(
            "Apply Course Plan CO Weightage Distribution",
            value=has_plan,
            help="Distributes marks proportionally to Course Outcomes (CO1..CO5) in the course plan."
        )
    with c_obe2:
        use_pyq_patterns = st.checkbox(
            "Incorporate PYQ Style and Rigor",
            value=has_pyqs,
            help="Mirrors realistic question formats and depth from past examination papers."
        )

    if st.button("Generate Examination Paper", use_container_width=True):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload lecture materials or PYQs before generating an exam paper.")
        else:
            with st.spinner("Synthesizing curriculum, aligning CO marks distribution, and structuring Bloom's sections..."):
                try:
                    co_context = ""
                    if use_co_weightage and has_plan:
                        co_context = "\n".join([f"{c.code} ({c.weightage}): {c.description} [Bloom: {c.bloom_level}]" for c in st.session_state.course_plan_data.cos])
                    
                    pyq_ctx = ""
                    if use_pyq_patterns and has_pyqs:
                        pyq_ctx = st.session_state.pyq_text

                    paper = generate_exam_paper(
                        kb=st.session_state.kb,
                        exam_type=exam_type,
                        total_marks=total_marks,
                        duration_mins=duration_mins,
                        difficulty=difficulty,
                        course_name=course_name,
                        include_rubric=include_rubric,
                        course_plan_context=co_context,
                        pyq_context=pyq_ctx,
                        model_name=model_choice
                    )
                    st.session_state.generated_exam = paper
                except Exception as e:
                    st.error(f"Failed to generate exam paper: {e}")

    if st.session_state.generated_exam:
        st.markdown("---")
        st.download_button(
            label="Download Examination Paper (.md)",
            data=st.session_state.generated_exam,
            file_name=f"{exam_type.replace(' ', '_')}_{course_name.replace(' ', '_')}.md",
            mime="text/markdown"
        )
        st.markdown(st.session_state.generated_exam)


# ==========================================================
# TAB 4: INTERACTIVE MCQ ASSESSMENT
# ==========================================================
with tab_quiz:
    st.subheader("Diagnostic Multiple Choice Assessment")
    st.caption("Active-recall questions with explanations and remedial slide references.")

    q_col1, q_col2, q_col3 = st.columns([1, 1, 2])
    with q_col1:
        num_mcqs = st.slider("Number of MCQs:", min_value=3, max_value=15, value=5)
    with q_col2:
        mcq_diff = st.selectbox("Difficulty:", ["Easy", "Medium", "Hard"], index=1)
    with q_col3:
        topic_options = ["All Uploaded Topics"]
        if has_plan and st.session_state.course_plan_data.cos:
            topic_options.extend([f"{c.code}: {c.description[:35]}..." for c in st.session_state.course_plan_data.cos])
        topic_focus = st.selectbox("Topic / CO Focus:", options=topic_options, index=0)

    if st.button("Generate Diagnostic Quiz"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload lecture materials in the sidebar.")
        else:
            with st.spinner("Formulating diagnostic MCQs from course materials..."):
                try:
                    mcqs = generate_mcqs(
                        kb=st.session_state.kb,
                        num_questions=num_mcqs,
                        difficulty=mcq_diff,
                        topic_focus=topic_focus,
                        model_name=model_choice
                    )
                    st.session_state.generated_mcqs = mcqs
                    st.session_state.quiz_submitted = False
                    st.session_state.user_quiz_answers = {}
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to generate MCQs: {e}")

    # Display Quiz Form
    if st.session_state.generated_mcqs:
        st.markdown("---")
        with st.form("quiz_form"):
            for item in st.session_state.generated_mcqs:
                qid = item.get("id", 1)
                st.markdown(f"**Q{qid}. {item.get('question')}**")
                options_dict = item.get("options", {})
                
                opts = [f"{k}: {v}" for k, v in options_dict.items()]
                selected = st.radio(
                    f"Select answer for Q{qid}:",
                    options=opts,
                    key=f"mcq_{qid}",
                    index=None,
                    label_visibility="collapsed"
                )
                if selected:
                    st.session_state.user_quiz_answers[qid] = selected.split(":")[0].strip()
                st.write("")

            submit_quiz = st.form_submit_button("Submit Assessment")

        if submit_quiz:
            st.session_state.quiz_submitted = True

        if st.session_state.quiz_submitted:
            score = 0
            total_q = len(st.session_state.generated_mcqs)
            
            for item in st.session_state.generated_mcqs:
                qid = item.get("id", 1)
                correct_opt = item.get("correct_option", "").strip().upper()
                user_opt = st.session_state.user_quiz_answers.get(qid, "").upper()
                if user_opt == correct_opt:
                    score += 1

            percentage = (score / total_q) * 100
            st.markdown("### Assessment Results & Breakdown")
            
            if percentage >= 80:
                st.success(f"Score: {score}/{total_q} ({percentage:.0f}%) — High Proficiency")
            elif percentage >= 50:
                st.warning(f"Score: {score}/{total_q} ({percentage:.0f}%) — Satisfactory. Review remedial concepts below.")
            else:
                st.error(f"Score: {score}/{total_q} ({percentage:.0f}%) — Remedial Review Recommended. See slide pointers below.")

            for item in st.session_state.generated_mcqs:
                qid = item.get("id", 1)
                correct_opt = item.get("correct_option", "").strip().upper()
                user_opt = st.session_state.user_quiz_answers.get(qid, "None").upper()
                is_correct = (user_opt == correct_opt)

                with st.expander(
                    f"[{'Correct' if is_correct else 'Incorrect'}] Q{qid}: {item.get('question')} (Selected: {user_opt} | Key: {correct_opt})",
                    expanded=not is_correct
                ):
                    st.markdown(f"**Explanation:** {item.get('explanation')}")


# ==========================================================
# TAB 5: PRE-EXAM CRAM & REVISION SHEET
# ==========================================================
with tab_cheat:
    st.subheader("1-Page Pre-Exam Cram Sheet")
    st.caption("Distills course slides into core formulas, essential definitions, and high-yield concepts.")

    if st.button("Generate Revision Sheet"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload course material in the sidebar.")
        else:
            with st.spinner("Extracting definitions, formulas, and high-yield concepts..."):
                try:
                    sheet = generate_revision_cheat_sheet(
                        kb=st.session_state.kb,
                        model_name=model_choice
                    )
                    st.session_state.cheat_sheet = sheet
                except Exception as e:
                    st.error(f"Error generating cram sheet: {e}")

    if st.session_state.cheat_sheet:
        st.markdown("---")
        st.download_button(
            label="Download Revision Sheet (.md)",
            data=st.session_state.cheat_sheet,
            file_name="Pre_Exam_Cram_Sheet.md",
            mime="text/markdown"
        )
        st.markdown(st.session_state.cheat_sheet)
