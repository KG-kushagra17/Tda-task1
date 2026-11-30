import os
import streamlit as st
from dotenv import load_dotenv

# Load local environment variables if available
load_dotenv()

from rag_slcm.document_loader import load_uploaded_file, DocumentUnit
from rag_slcm.rag_engine import CourseKnowledgeBase
from rag_slcm.generators import (
    configure_gemini,
    answer_student_question,
    generate_exam_paper,
    generate_mcqs,
    generate_revision_cheat_sheet,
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

# Custom styling for academic cards and badges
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
    .stat-badge {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 0.9rem;
        color: #1D4ED8;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
        margin-bottom: 8px;
    }
    .citation-box {
        background-color: #F8FAFC;
        border-left: 4px solid #3B82F6;
        padding: 8px 12px;
        margin-top: 8px;
        font-size: 0.85rem;
        color: #334155;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)


# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/graduation-cap.png", width=90)
    st.markdown("### 🎓 RAG-SLCM Config")
    st.caption("AI Copilot for Student Learning & Course Management")
    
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
            st.success("API Key configured!", icon="✅")
    else:
        st.warning("Please provide your Gemini API key to run queries.", icon="⚠️")
        st.markdown("[Get Free Gemini API Key](https://aistudio.google.com/)")

    st.markdown("---")
    
    # 2. File Uploader for Lecture Slides, PDFs, Screenshots
    st.markdown("### 📂 Upload Study Material")
    uploaded_files = st.file_uploader(
        "Upload Lecture PDFs, PPTXs, or Screenshots:",
        type=["pdf", "pptx", "png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        help="Supports PDF slides/notes, PPTX lecture presentations, and PNG/JPG screenshot attachments."
    )

    if uploaded_files:
        new_files_count = 0
        for uf in uploaded_files:
            if uf.name not in st.session_state.uploaded_filenames:
                try:
                    units = load_uploaded_file(uf)
                    st.session_state.kb.add_units(units)
                    st.session_state.uploaded_filenames.add(uf.name)
                    new_files_count += 1
                except Exception as e:
                    st.error(f"Error loading {uf.name}: {e}")

        if new_files_count > 0:
            st.toast(f"Successfully processed {new_files_count} new file(s)!", icon="🎉")

    # Document Status Summary
    total_units = len(st.session_state.kb.units)
    total_files = len(st.session_state.uploaded_filenames)
    
    st.markdown(f"**Indexed Materials:**")
    st.markdown(f"- 📁 **Files:** `{total_files}`")
    st.markdown(f"- 📑 **Slides/Pages:** `{total_units}`")

    if total_files > 0:
        with st.expander("View Uploaded Files"):
            for fname in st.session_state.uploaded_filenames:
                st.write(f"• {fname}")

        if st.button("🗑️ Clear Knowledge Base", type="secondary"):
            st.session_state.kb.clear()
            st.session_state.uploaded_filenames.clear()
            st.session_state.chat_messages.clear()
            st.session_state.generated_exam = None
            st.session_state.generated_mcqs = []
            st.session_state.cheat_sheet = None
            st.rerun()

    st.markdown("---")
    st.caption("RAG-SLCM v0.1 • Built with Gemini Free Tier")


# --- MAIN INTERFACE HEADER ---
st.markdown('<div class="main-header">🎓 RAG-SLCM</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Retrieval-Augmented Generation for Student Learning & Examination Management</div>',
    unsafe_allow_html=True
)

if total_units == 0:
    st.info(
        "👈 **Get Started:** Upload lecture slides (.pdf, .pptx) or diagrams (.png, .jpg) in the sidebar to begin asking questions, generating exam papers, and taking adaptive quizzes!",
        icon="💡"
    )

# --- NAVIGATION TABS ---
tab_chat, tab_exam, tab_quiz, tab_cheat = st.tabs([
    "💬 Doubt Solver & Grounded Q&A",
    "📝 Exam Paper Generator (Mid/End-Sem)",
    "🎯 Interactive MCQ Assessment",
    "⚡ Pre-Exam Cram & Revision Sheet"
])


# ==========================================================
# TAB 1: GROUNDED Q&A & DOUBT SOLVER
# ==========================================================
with tab_chat:
    st.subheader("💬 Ask Any Question from Your Course Material")
    st.caption("Answers are strictly grounded in your uploaded slides with precise slide/page references.")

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

    # Optional screenshot attachment for the question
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

    # Chat input box
    prompt = st.chat_input("Ask a question about your lecture slides or formulas...")

    if prompt:
        if not is_configured:
            st.error("Please enter your Gemini API Key in the sidebar first.")
        elif total_units == 0:
            st.warning("Please upload at least one PDF, PPTX slide deck, or screenshot in the sidebar.")
        else:
            # Process optional image unit
            attached_units = []
            img_preview = None
            if question_image:
                from rag_slcm.document_loader import extract_from_image
                attached_units = extract_from_image(question_image.getvalue(), question_image.name)
                img_preview = question_image.getvalue()

            # Record user message
            user_msg = {"role": "user", "content": prompt}
            if img_preview:
                user_msg["attached_image"] = img_preview
            st.session_state.chat_messages.append(user_msg)
            
            with st.chat_message("user"):
                st.markdown(prompt)
                if img_preview:
                    st.image(img_preview, caption="Attached Query Diagram", width=300)

            # Generate AI Response
            with st.chat_message("assistant"):
                with st.spinner("Searching lecture slides and analyzing context..."):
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
# TAB 2: EXAM PAPER GENERATOR (MID-SEM & END-SEM)
# ==========================================================
with tab_exam:
    st.subheader("📝 Automated University Examination Paper Generator")
    st.caption("Generates Bloom's Taxonomy-aligned question papers for Mid-Semester or End-Semester exams, complete with rubrics.")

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
        course_name = st.text_input("Course Code / Title:", value="CS Course / Lecture Material")
        include_rubric = st.checkbox("Include Model Answers & Marking Scheme", value=True)

    if st.button("🚀 Generate Examination Paper", type="primary", use_container_width=True):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0:
            st.warning("Please upload lecture materials before generating an exam paper.")
        else:
            with st.spinner("Synthesizing course materials and structuring Bloom's Taxonomy sections..."):
                try:
                    paper = generate_exam_paper(
                        kb=st.session_state.kb,
                        exam_type=exam_type,
                        total_marks=total_marks,
                        duration_mins=duration_mins,
                        difficulty=difficulty,
                        course_name=course_name,
                        include_rubric=include_rubric,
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
        with st.container():
            st.markdown(st.session_state.generated_exam)


# ==========================================================
# TAB 3: INTERACTIVE MCQ ASSESSMENT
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
        topic_focus = st.text_input("Topic Focus (optional):", value="All Uploaded Topics")

    if st.button("⚡ Generate New Quiz", type="primary"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0:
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
                
                # Format options list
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

        # Display Results and Remedial Feedback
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
# TAB 4: PRE-EXAM CRAM & REVISION SHEET
# ==========================================================
with tab_cheat:
    st.subheader("⚡ 1-Page Pre-Exam Cram Sheet & High-Yield Summary")
    st.caption("Distills the entire lecture deck into core formulas, essential definitions, and top exam traps.")

    if st.button("📖 Generate Pre-Exam Cram Sheet", type="primary"):
        if not is_configured:
            st.error("Please configure your Gemini API Key in the sidebar.")
        elif total_units == 0:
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
