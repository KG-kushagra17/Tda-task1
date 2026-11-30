import os
import streamlit as st
from dotenv import load_dotenv

# Load local environment variables if available
load_dotenv()

from rag_slcm.document_loader import load_uploaded_file, DocumentUnit
from rag_slcm.rag_engine import CourseKnowledgeBase
from rag_slcm.course_plan import parse_course_plan, analyze_pyqs_and_trends, CoursePlanData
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
    page_title="RAG-SLCM | AI Course Copilot",
    page_icon="🎓",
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

# Custom styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 12px;
    }
    .co-badge-high {
        background-color: #FEE2E2;
        border: 1px solid #FCA5A5;
        color: #991B1B;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 0.8rem;
    }
    .co-badge-med {
        background-color: #FEF3C7;
        border: 1px solid #FCD34D;
        color: #92400E;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .co-badge-norm {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        color: #1E40AF;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)


# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/graduation-cap.png", width=90)
    st.markdown("### 🎓 RAG-SLCM Control")
    st.caption("Course Management, Outcomes & Examination Copilot")
    
    # 1. API Key Input
    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API Key (Free Tier):",
        value=env_key,
        type="password",
        help="Get your free API key at https://aistudio.google.com/"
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
            st.success("API Key active!", icon="✅")
    else:
        st.warning("Please provide your Gemini API key.", icon="⚠️")

    st.markdown("---")
    
    # 2. File Uploaders
    st.markdown("#### 1️⃣ Lecture Slides & Materials")
    uploaded_lecture_files = st.file_uploader(
        "Upload Slides (.pptx), Notes (.pdf), Screenshots (.png/.jpg):",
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
            st.toast(f"Added {new_count} lecture file(s) to Knowledge Base!", icon="📚")

    st.markdown("#### 2️⃣ Course Plan / Syllabus (OBE)")
    course_plan_file = st.file_uploader(
        "Upload Course Plan with Marks/CO Weightage:",
        type=["pdf", "txt", "docx", "md"],
        key="uploader_course_plan",
        help="Course plan specifying Course Outcomes (CO1..CO5) and marks weightage."
    )

    if course_plan_file and is_configured:
        if st.session_state.course_plan_data is None or course_plan_file.name != getattr(st.session_state.course_plan_data, "filename", ""):
            with st.spinner("Analyzing Course Outcomes and weightage blueprint..."):
                try:
                    units = load_uploaded_file(course_plan_file)
                    combined_text = "\n\n".join([u.text_content for u in units])
                    parsed_plan = parse_course_plan(combined_text, model_name=model_choice)
                    parsed_plan.filename = course_plan_file.name
                    st.session_state.course_plan_data = parsed_plan
                    st.toast(f"Parsed {len(parsed_plan.cos)} Course Outcomes from Course Plan!", icon="📋")
                except Exception as e:
                    st.error(f"Failed to parse course plan: {e}")

    st.markdown("#### 3️⃣ Previous Year Questions (PYQs)")
    pyq_file = st.file_uploader(
        "Upload Past Exam Papers / PYQs:",
        type=["pdf", "txt", "docx", "md"],
        key="uploader_pyqs",
        help="Past Mid-Sem or End-Sem examination question papers."
    )

    if pyq_file and pyq_file.name != st.session_state.pyq_filename:
        try:
            units = load_uploaded_file(pyq_file)
            st.session_state.pyq_text = "\n\n".join([u.text_content for u in units])
            st.session_state.pyq_filename = pyq_file.name
            st.session_state.pyq_analysis = None
            st.toast(f"Loaded PYQs from {pyq_file.name}!", icon="📑")
        except Exception as e:
            st.error(f"Failed to load PYQs: {e}")

    st.markdown("---")
    
    # Status Badges
    total_units = len(st.session_state.kb.units)
    has_plan = st.session_state.course_plan_data is not None
    has_pyqs = bool(st.session_state.pyq_text.strip())

    st.markdown("**System Readiness:**")
    st.markdown(f"- 📑 Slides & Notes: `{total_units} unit(s)`")
    st.markdown(f"- 📋 Course Plan (COs): {'`Loaded ✅`' if has_plan else '`Not Loaded ⚠️`'}")
    st.markdown(f"- 📝 Past Papers (PYQs): {'`Loaded ✅`' if has_pyqs else '`Not Loaded ⚠️`'}")

    if total_units > 0 or has_plan or has_pyqs:
        if st.button("🗑️ Reset All", type="secondary"):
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
st.markdown('<div class="main-header">🎓 RAG-SLCM</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Retrieval-Augmented Generation for Student Learning & Course Management with Outcome-Based Education (OBE)</div>',
    unsafe_allow_html=True
)

# Navigation Tabs
tab_chat, tab_plan, tab_exam, tab_quiz, tab_cheat = st.tabs([
    "💬 Doubt Solver & Grounded Q&A",
    "🎯 Strategic Prep & Course Plan (Weightage & PYQs)",
    "📝 Exam Paper Generator (Mid/End-Sem)",
    "🎯 Interactive MCQ Assessment",
    "⚡ Pre-Exam Cram Sheet"
])


# ==========================================================
# TAB 1: GROUNDED Q&A & DOUBT SOLVER
# ==========================================================
with tab_chat:
    st.subheader("💬 Ask Any Question from Your Course Material")
    st.caption("Answers are strictly grounded in your lecture slides with precise slide/page references.")

    # Display chat history
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "citations" in msg and msg["citations"]:
                with st.expander("📚 Source Slide References"):
                    for c in msg["citations"]:
                        st.markdown(f"- `{c}`")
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
            st.caption(f"📎 Attached: {question_image.name}")

    prompt = st.chat_input("Ask a question about your lecture slides or formulas...")

    if prompt:
        if not is_configured:
            st.error("Please enter your Gemini API Key in the sidebar first.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload at least one lecture slide deck, notes, or PYQ file in the sidebar.")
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
                with st.spinner("Searching lecture slides and grounding context..."):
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
                            with st.expander("📚 Source Slide References"):
                                for c in citations:
                                    st.markdown(f"- `{c}`")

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
    st.subheader("🎯 Strategic Preparation: Course Outcome Weightage & PYQ Trends")
    st.caption("Maximize study efficiency by focusing on high-weightage Course Outcomes (COs) and frequently recurring exam themes.")

    if not has_plan and not has_pyqs:
        st.info(
            "👈 **Upload a Course Plan or PYQs in the sidebar** to unlock Course Outcome weightage analysis, high-yield topic ranking, and past paper trend prediction!\n\n"
            "Try uploading `sample_materials/Course_Plan_ML.txt` and `sample_materials/Previous_Year_Questions_ML.txt`.",
            icon="💡"
        )
    else:
        # SECTION A: COURSE PLAN & CO BREAKDOWN
        if has_plan:
            cp: CoursePlanData = st.session_state.course_plan_data
            st.markdown(f"### 📋 Course: **{cp.course_name}**")
            
            if cp.cos:
                st.markdown("#### 📊 Course Outcomes & Examination Weightage Blueprint")
                cols = st.columns(len(cp.cos))
                for idx, co in enumerate(cp.cos):
                    with cols[idx]:
                        # Assign color based on weightage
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
                st.info(f"💡 **Accreditation / Weightage Summary:** {cp.high_weightage_summary}")

        st.markdown("---")

        # SECTION B: PYQ TREND ANALYSIS & PREDICTIONS
        if has_pyqs:
            st.markdown("### 📑 Previous Year Questions (PYQ) Pattern & Trend Analysis")
            
            if st.button("🔥 Run PYQ Recurrence & Trend Analysis", type="primary"):
                if not is_configured:
                    st.error("Please configure your Gemini API Key in the sidebar.")
                else:
                    with st.spinner("Correlating PYQs with course curriculum and identifying repeat patterns..."):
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
        st.markdown("### 🗺️ High-Yield Strategic Revision Roadmap")
        st.caption("Generates a prioritized study schedule directing your limited revision hours to the highest-scoring topics.")

        if st.button("🚀 Generate High-Yield Study Plan", type="primary"):
            if not is_configured:
                st.error("Please configure your Gemini API Key in the sidebar.")
            else:
                with st.spinner("Synthesizing weightages, PYQs, and slide contents into an optimal study roadmap..."):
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
    st.subheader("📝 Automated University Examination Paper Generator")
    st.caption("Generates Bloom's Taxonomy-aligned question papers with Course Outcome (CO) weightage enforcement.")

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
            "⚖️ Enforce Course Plan CO Weightage Distribution",
            value=has_plan,
            help="Distributes marks strictly according to Course Outcomes (CO1..CO5) in the uploaded course plan."
        )
    with c_obe2:
        use_pyq_patterns = st.checkbox(
            "📑 Incorporate PYQ Question Style & Difficulty Rigor",
            value=has_pyqs,
            help="Mirrors realistic question formats and depth from uploaded past exam papers."
        )

    if st.button("🚀 Generate Examination Paper", type="primary", use_container_width=True):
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
            label="📥 Download Exam Paper (.md)",
            data=st.session_state.generated_exam,
            file_name=f"{exam_type.replace(' ', '_')}_{course_name.replace(' ', '_')}.md",
            mime="text/markdown"
        )
        st.markdown(st.session_state.generated_exam)


# ==========================================================
# TAB 4: INTERACTIVE MCQ ASSESSMENT
# ==========================================================
with tab_quiz:
    st.subheader("🎯 Interactive MCQ Assessment & Knowledge Gap Diagnostic")
    st.caption("Generate active-recall multiple choice questions from your slides with instant feedback and slide explanations.")

    q_col1, q_col2, q_col3 = st.columns([1, 1, 2])
    with q_col1:
        num_mcqs = st.slider("Number of MCQs:", min_value=3, max_value=15, value=5)
    with q_col2:
        mcq_diff = st.selectbox("Difficulty:", ["Easy", "Medium", "Hard"], index=1)
    with q_col3:
        # Prepopulate with available COs if plan is uploaded
        topic_options = ["All Uploaded Topics"]
        if has_plan and st.session_state.course_plan_data.cos:
            topic_options.extend([f"{c.code}: {c.description[:35]}..." for c in st.session_state.course_plan_data.cos])
        topic_focus = st.selectbox("Topic / CO Focus:", options=topic_options, index=0)

    if st.button("⚡ Generate New Quiz", type="primary"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload lecture materials in the sidebar.")
        else:
            with st.spinner("Generating diagnostic MCQs from lecture slides..."):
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

            submit_quiz = st.form_submit_button("✅ Submit Answers & Grade Test", type="primary")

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
            st.markdown("### 📊 Quiz Results & Diagnostic Breakdown")
            
            if percentage >= 80:
                st.success(f"Excellent! Your Score: **{score}/{total_q} ({percentage:.0f}%)** 🏆")
            elif percentage >= 50:
                st.warning(f"Good effort! Your Score: **{score}/{total_q} ({percentage:.0f}%)** 📚 Review weak areas below.")
            else:
                st.error(f"Needs Revision. Your Score: **{score}/{total_q} ({percentage:.0f}%)** ⚠️ Check remedial slide notes below.")

            for item in st.session_state.generated_mcqs:
                qid = item.get("id", 1)
                correct_opt = item.get("correct_option", "").strip().upper()
                user_opt = st.session_state.user_quiz_answers.get(qid, "None").upper()
                is_correct = (user_opt == correct_opt)

                with st.expander(
                    f"{'✅' if is_correct else '❌'} Q{qid}: {item.get('question')} (Your Answer: {user_opt} | Correct: {correct_opt})",
                    expanded=not is_correct
                ):
                    st.markdown(f"**Explanation:** {item.get('explanation')}")


# ==========================================================
# TAB 5: PRE-EXAM CRAM & REVISION SHEET
# ==========================================================
with tab_cheat:
    st.subheader("⚡ 1-Page Pre-Exam Cram Sheet & High-Yield Summary")
    st.caption("Distills the entire lecture deck into core formulas, essential definitions, and top exam traps.")

    if st.button("📖 Generate Pre-Exam Cram Sheet", type="primary"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0 and not has_pyqs:
            st.warning("Please upload course material in the sidebar.")
        else:
            with st.spinner("Extracting golden definitions, formulas, and high-yield pitfalls..."):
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
            label="📥 Download Cram Sheet (.md)",
            data=st.session_state.cheat_sheet,
            file_name="Pre_Exam_Cram_Sheet.md",
            mime="text/markdown"
        )
        st.markdown(st.session_state.cheat_sheet)
