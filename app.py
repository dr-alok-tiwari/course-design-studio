from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import streamlit as st

from templates.course_profile_template import generate_course_profile_tex
from templates.clo_plo_template import generate_clo_plo_tex
from templates.rubric_template import generate_rubric_tex
from templates.quiz_template import generate_quiz_tex, make_questions
from templates.exam_template import generate_exam_tex
from templates.ppt_template import generate_slide_outline, outline_to_markdown
from utils.docx_utils import build_docx, study_material_sections
from utils.pptx_utils import build_pptx
from utils.prompt_utils import build_prompt
from utils.validation_utils import audit_project, missing_inputs
from utils.zip_utils import build_project_zip

APP_DIR = Path(__file__).resolve().parent

st.set_page_config(page_title="Course Design and Development Studio", page_icon="📚", layout="wide")

CUSTOM_CSS = """
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #f7f9fc; border: 1px solid #e2e8f0; padding: 12px; border-radius: 14px;}
.stButton button, .stDownloadButton button {border-radius: 10px;}
.small-note {font-size: 0.88rem; color: #475569;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def load_sample() -> dict:
    with open(APP_DIR / "data" / "sample_course_project.json", "r", encoding="utf-8") as f:
        return json.load(f)


def init_state():
    if "project" not in st.session_state:
        st.session_state.project = load_sample()
    if "last_tex" not in st.session_state:
        st.session_state.last_tex = ""


def save_course_form(course: dict):
    st.session_state.project["course"] = course


def df_to_records(df: pd.DataFrame) -> list[dict]:
    return df.fillna("").to_dict(orient="records")


def records_to_df(records: list[dict], columns: list[str]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(records).reindex(columns=columns)


def download_tex(label: str, content: str, filename: str):
    st.download_button(label, content.encode("utf-8"), file_name=filename, mime="text/x-tex")


def page_home(project: dict):
    st.title("Course Design and Development Studio")
    st.caption("Offline/no-API studio for course profile, CLO–PLO mapping, rubrics, quizzes, exam papers, PPT outlines, study material, examples, and gamification plans.")
    course = project.get("course", {})
    audit = audit_project(project)
    missing = missing_inputs(project)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Course", course.get("course_title", "Not set")[:35])
    c2.metric("Programme", course.get("program", "Not set"))
    c3.metric("Audit Score", f"{audit['score']}%")
    c4.metric("Status", audit["overall"])

    st.subheader("Project Overview")
    st.write({
        "Academic Year": course.get("academic_year"),
        "Term": course.get("term"),
        "Credits": course.get("credits"),
        "Sessions": course.get("sessions_count"),
        "Instructor": course.get("instructor"),
    })

    if missing:
        st.warning("Missing or incomplete items: " + ", ".join(missing))
    else:
        st.success("Core project inputs are complete enough for export.")

    st.subheader("Completion Tracker")
    tracker = pd.DataFrame(audit["checks"])
    st.dataframe(tracker, use_container_width=True, hide_index=True)

    with st.expander("Load / Reset Project"):
        uploaded = st.file_uploader("Upload a previously exported course_project.json", type=["json"])
        if uploaded:
            st.session_state.project = json.loads(uploaded.read().decode("utf-8"))
            st.success("Project loaded. Use the sidebar to review and export.")
            st.rerun()
        if st.button("Reset to sample project"):
            st.session_state.project = load_sample()
            st.rerun()


def page_course_profile(project: dict):
    st.header("1. Course Profile Builder")
    course = project.get("course", {})
    with st.form("course_form"):
        c1, c2, c3 = st.columns(3)
        course_title = c1.text_input("Course title", course.get("course_title", ""))
        program = c2.selectbox("Audience / Programme", ["PGDM–BDA", "PGDM–HCM", "PGDM Core", "FPM", "Executive Education / MDP", "FDP", "MBA", "Undergraduate", "Custom"], index=0 if course.get("program") not in ["PGDM–HCM", "PGDM Core", "FPM", "Executive Education / MDP", "FDP", "MBA", "Undergraduate", "Custom"] else ["PGDM–BDA", "PGDM–HCM", "PGDM Core", "FPM", "Executive Education / MDP", "FDP", "MBA", "Undergraduate", "Custom"].index(course.get("program")))
        academic_year = c3.text_input("Academic year", course.get("academic_year", "2026--27"))
        c1, c2, c3, c4 = st.columns(4)
        course_type = c1.text_input("Course type", course.get("course_type", "Core / Elective"))
        credits = c2.text_input("Credits", course.get("credits", "2"))
        term = c3.text_input("Term", course.get("term", "I"))
        sessions_count = c4.text_input("Number of sessions", course.get("sessions_count", "16"))
        c1, c2, c3 = st.columns(3)
        session_duration = c1.text_input("Session duration", course.get("session_duration", "75 minutes"))
        mode = c2.selectbox("Mode", ["Offline", "Online", "Blended", "Online / Offline"], index=["Offline", "Online", "Blended", "Online / Offline"].index(course.get("mode", "Offline")) if course.get("mode", "Offline") in ["Offline", "Online", "Blended", "Online / Offline"] else 0)
        instructor = c3.text_input("Instructor", course.get("instructor", ""))
        email = st.text_input("Email", course.get("email", ""))
        tools = st.text_area("Tools/software, one per line", course.get("tools", ""), height=90)
        description = st.text_area("Brief course description", course.get("description", ""), height=120)
        relevance = st.text_area("Course relevance", course.get("relevance", ""), height=80)
        prerequisites = st.text_area("Prerequisites", course.get("prerequisites", ""), height=80)
        teaching_methods = st.text_area("Teaching-learning methods", course.get("teaching_methods", ""), height=90)
        submitted = st.form_submit_button("Save course basics")
        if submitted:
            save_course_form({
                "course_title": course_title, "program": program, "academic_year": academic_year,
                "course_type": course_type, "credits": credits, "term": term, "sessions_count": sessions_count,
                "session_duration": session_duration, "mode": mode, "instructor": instructor, "email": email,
                "tools": tools, "description": description, "relevance": relevance, "prerequisites": prerequisites,
                "teaching_methods": teaching_methods
            })
            st.success("Course basics saved.")

    st.subheader("CLOs")
    clo_df = records_to_df(project.get("clos", []), ["text", "bloom", "plos"])
    edited_clo = st.data_editor(clo_df, num_rows="dynamic", use_container_width=True, key="clo_editor")
    if st.button("Save CLOs"):
        project["clos"] = df_to_records(edited_clo)
        st.success("CLOs saved.")

    st.subheader("Modules")
    mod_df = records_to_df(project.get("modules", []), ["module", "sessions", "description"])
    edited_mod = st.data_editor(mod_df, num_rows="dynamic", use_container_width=True, key="module_editor")
    if st.button("Save modules"):
        project["modules"] = df_to_records(edited_mod)
        st.success("Modules saved.")

    st.subheader("Evaluation Components")
    eval_df = records_to_df(project.get("evaluations", []), ["method", "weight", "when", "clos"])
    edited_eval = st.data_editor(eval_df, num_rows="dynamic", use_container_width=True, key="eval_editor")
    if st.button("Save evaluations"):
        project["evaluations"] = df_to_records(edited_eval)
        st.success("Evaluations saved.")

    st.subheader("Session Plan")
    sess_df = records_to_df(project.get("sessions", []), ["no", "topic", "faculty", "activity", "clos", "mode"])
    edited_sess = st.data_editor(sess_df, num_rows="dynamic", use_container_width=True, key="session_editor")
    if st.button("Save session plan"):
        project["sessions"] = df_to_records(edited_sess)
        st.success("Session plan saved.")

    project["readings"] = st.text_area("Readings / learning resources, one per line", project.get("readings", ""), height=100)
    tex = generate_course_profile_tex(project)
    st.subheader("LaTeX Preview")
    st.code(tex[:5000] + ("\n..." if len(tex) > 5000 else ""), language="latex")
    download_tex("Download course_profile.tex", tex, "course_profile.tex")


def page_clo_plo(project: dict):
    st.header("2. CLO–PLO Mapping Studio")
    c1, c2, c3 = st.columns(3)
    project["mapping_component"] = c1.text_input("Evaluation component", project.get("mapping_component", "Assessment"))
    project["mapping_marks"] = c2.text_input("Total marks", project.get("mapping_marks", ""))
    project["mapping_duration"] = c3.text_input("Duration", project.get("mapping_duration", ""))
    map_df = records_to_df(project.get("clo_mappings", []), ["q_no", "task", "clo", "plo", "traits", "remark"])
    if map_df.empty and project.get("clos"):
        rows = []
        for i, c in enumerate(project["clos"], 1):
            rows.append({"q_no": str(i), "task": f"{i}.1", "clo": f"CLO{i} – {c.get('text','')}", "plo": c.get("plos", ""), "traits": "Conceptual clarity, application, interpretation", "remark": "---"})
        map_df = pd.DataFrame(rows)
    edited = st.data_editor(map_df, num_rows="dynamic", use_container_width=True)
    if st.button("Save CLO–PLO mapping"):
        project["clo_mappings"] = df_to_records(edited)
        st.success("Mapping saved.")
    tex = generate_clo_plo_tex(project)
    st.code(tex[:5000] + ("\n..." if len(tex) > 5000 else ""), language="latex")
    download_tex("Download clo_plo_mapping.tex", tex, "clo_plo_mapping.tex")


def page_rubrics(project: dict):
    st.header("3. Rubric Design Studio")
    project["rubric_assessment"] = st.text_input("Assessment name", project.get("rubric_assessment", "Course Assessment"))
    rub_df = records_to_df(project.get("rubrics", []), ["clo", "below", "meets", "exceeds"])
    if rub_df.empty and project.get("clos"):
        rows = []
        for i, c in enumerate(project["clos"], 1):
            rows.append({"clo": f"CLO-{i}: {c.get('text','')}", "below": "Incomplete or weak response.", "meets": "Satisfactory response with correct application.", "exceeds": "Strong, insightful, and action-oriented response."})
        rub_df = pd.DataFrame(rows)
    edited = st.data_editor(rub_df, num_rows="dynamic", use_container_width=True)
    if st.button("Save rubric"):
        project["rubrics"] = df_to_records(edited)
        st.success("Rubric saved.")
    tex = generate_rubric_tex(project)
    st.code(tex[:5000] + ("\n..." if len(tex) > 5000 else ""), language="latex")
    download_tex("Download course_rubric.tex", tex, "course_rubric.tex")


def page_quiz(project: dict):
    st.header("4. Quiz Generator")
    quiz = project.get("quiz", {})
    c1, c2, c3, c4 = st.columns(4)
    quiz["quiz_no"] = c1.text_input("Quiz label", quiz.get("quiz_no", "Quiz--1"))
    quiz["duration"] = c2.text_input("Duration", quiz.get("duration", "15 Minutes"))
    quiz["marks"] = c3.number_input("Total marks", min_value=1, value=int(quiz.get("marks", 15)))
    quiz["total_questions"] = c4.number_input("Number of questions", min_value=1, max_value=100, value=int(quiz.get("total_questions", 15)))
    c1, c2, c3 = st.columns(3)
    easy = c1.number_input("Easy questions", min_value=0, value=int(quiz.get("difficulty_mix", {}).get("Easy", 5)))
    moderate = c2.number_input("Moderate questions", min_value=0, value=int(quiz.get("difficulty_mix", {}).get("Moderate", 5)))
    difficult = c3.number_input("Difficult questions", min_value=0, value=int(quiz.get("difficulty_mix", {}).get("Difficult", 5)))
    quiz["difficulty_mix"] = {"Easy": easy, "Moderate": moderate, "Difficult": difficult}
    quiz["topics"] = st.text_area("Topics covered, one per line", quiz.get("topics", ""), height=100)
    quiz["exam_type"] = st.selectbox("Quiz type", ["Closed Book", "Open Book"], index=0 if quiz.get("exam_type", "Closed Book") == "Closed Book" else 1)
    quiz["include_answer_key"] = st.checkbox("Include faculty-only answer key", value=quiz.get("include_answer_key", True))
    if st.button("Generate editable question bank"):
        topics = [x.strip() for x in quiz.get("topics", "").splitlines() if x.strip()]
        quiz["questions"] = make_questions(topics, int(quiz["total_questions"]), quiz["difficulty_mix"])
    project["quiz"] = quiz
    if quiz.get("questions"):
        qdf = pd.DataFrame(quiz["questions"])
        edited = st.data_editor(qdf, use_container_width=True, num_rows="dynamic")
        if st.button("Save question edits"):
            quiz["questions"] = df_to_records(edited)
            st.success("Questions saved.")
    tex = generate_quiz_tex(project)
    st.code(tex[:5000] + ("\n..." if len(tex) > 5000 else ""), language="latex")
    download_tex("Download quiz_paper.tex", tex, "quiz_paper.tex")


def page_exam(project: dict):
    st.header("5. Exam Paper Generator")
    exam = project.get("exam", {})
    c1, c2, c3, c4 = st.columns(4)
    exam["exam_type"] = c1.text_input("Exam type", exam.get("exam_type", "Mid Term Examination"))
    exam["duration"] = c2.text_input("Duration", exam.get("duration", "2 Hours"))
    exam["marks"] = c3.number_input("Total marks", min_value=1, value=int(exam.get("marks", 54)))
    exam["marks_per_question"] = c4.number_input("Marks per question", min_value=1, value=int(exam.get("marks_per_question", 18)))
    c1, c2, c3 = st.columns(3)
    exam["weightage"] = c1.text_input("Weightage", exam.get("weightage", "30%"))
    exam["book_type"] = c2.selectbox("Book type", ["Open Book", "Closed Book"], index=0 if exam.get("book_type", "Open Book") == "Open Book" else 1)
    exam["domain"] = c3.selectbox("Domain context", ["Business Analytics", "Healthcare", "Core Management"], index=["Business Analytics", "Healthcare", "Core Management"].index(exam.get("domain", "Business Analytics")) if exam.get("domain", "Business Analytics") in ["Business Analytics", "Healthcare", "Core Management"] else 0)
    exam["topics"] = st.text_area("Topics / analytical themes", exam.get("topics", ""), height=90)
    exam["include_marking_scheme"] = st.checkbox("Include faculty-only marking guide", value=exam.get("include_marking_scheme", True))
    project["exam"] = exam
    tex = generate_exam_tex(project)
    st.code(tex[:5000] + ("\n..." if len(tex) > 5000 else ""), language="latex")
    download_tex("Download exam_paper.tex", tex, "exam_paper.tex")


def page_ppt(project: dict):
    st.header("6. Classroom PPT Generator")
    project["ppt_topic"] = st.text_input("Topic", project.get("ppt_topic", project.get("course", {}).get("course_title", "")))
    project["ppt_slide_count"] = st.slider("Number of slides", 6, 40, int(project.get("ppt_slide_count", 12)))
    slides = generate_slide_outline(project, project["ppt_topic"], project["ppt_slide_count"])
    st.dataframe(pd.DataFrame(slides), use_container_width=True, hide_index=True)
    md = outline_to_markdown(slides)
    st.download_button("Download PPT outline (.md)", md.encode("utf-8"), "classroom_ppt_outline.md")
    pptx_bytes = build_pptx(slides, project.get("course", {}).get("course_title", "Classroom Slides"))
    st.download_button("Download classroom_slides.pptx", pptx_bytes, "classroom_slides.pptx", mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")


def page_study_material(project: dict):
    st.header("7. Study Material Generator")
    project["study_topic"] = st.text_input("Study material topic", project.get("study_topic", project.get("course", {}).get("course_title", "")))
    sections = study_material_sections(project, project["study_topic"])
    for heading, body in sections:
        with st.expander(heading, expanded=heading == "Concept explanation"):
            st.write(body)
    docx = build_docx("Study Material", sections)
    st.download_button("Download study_material.docx", docx, "study_material.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


def page_examples(project: dict):
    st.header("8. Examples and Caselets Studio")
    audience = project.get("course", {}).get("program", "PGDM")
    domain_examples = {
        "PGDM–BDA": ["Dashboard failure in sales review", "Forecast error interpretation", "Chart redesign for executive reporting"],
        "PGDM–HCM": ["Patient waiting time dashboard", "Readmission reduction caselet", "Claim denial analytics"],
        "PGDM Core": ["Marketing campaign interpretation", "HR attrition decision", "Inventory bottleneck"],
    }
    examples = domain_examples.get(audience, ["Managerial decision caselet", "Dashboard interpretation", "Evidence-based recommendation"])
    rows = []
    for ex in examples:
        rows.append({"caselet": ex, "concept": project.get("study_topic", "Selected concept"), "discussion_question": "What evidence supports the decision, and what is still uncertain?", "instructor_note": "Push students to separate observation, interpretation, and recommendation."})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    md = "# Examples and Caselets\n\n" + "\n\n".join([f"## {r['caselet']}\nConcept: {r['concept']}\n\nDiscussion: {r['discussion_question']}\n\nInstructor note: {r['instructor_note']}" for r in rows])
    st.download_button("Download examples_caselets.md", md.encode("utf-8"), "examples_caselets.md")


def page_gamification(project: dict):
    st.header("9. Gamification Studio")
    ideas = [
        {"idea": "Dashboard Critique Battle", "duration": "20 minutes", "group_size": "4-5", "rules": "Teams critique and redesign a weak dashboard.", "scoring": "Clarity 30, evidence 30, actionability 40"},
        {"idea": "Decision Room Simulation", "duration": "30 minutes", "group_size": "5-6", "rules": "Teams act as senior managers using incomplete data.", "scoring": "Assumption quality, decision logic, communication"},
        {"idea": "Concept Card Sprint", "duration": "15 minutes", "group_size": "3-4", "rules": "Each team teaches one concept with an example.", "scoring": "Accuracy, simplicity, relevance"},
        {"idea": "Exit Ticket", "duration": "5 minutes", "group_size": "Individual", "rules": "Write one application and one doubt.", "scoring": "Completion and reflection quality"},
    ]
    st.dataframe(pd.DataFrame(ideas), use_container_width=True, hide_index=True)
    md = "# Gamification Plan\n\n" + "\n\n".join([f"## {i['idea']}\nDuration: {i['duration']}\nGroup size: {i['group_size']}\nRules: {i['rules']}\nScoring: {i['scoring']}" for i in ideas])
    st.download_button("Download gamification_plan.md", md.encode("utf-8"), "gamification_plan.md")


def page_prompt_builder(project: dict):
    st.header("10. Prompt Builder")
    task = st.selectbox("Prompt type", ["Course profile generation", "CLO writing", "CLO-PLO mapping", "Rubric generation", "Quiz creation", "Case exam generation", "PPT generation", "Study notes", "Examples", "Gamified activities"])
    prompt = build_prompt(project, task)
    st.text_area("Copy-ready prompt", prompt, height=360)
    st.download_button("Download prompt.txt", prompt.encode("utf-8"), "prompt.txt")


def page_export(project: dict):
    st.header("11. Export Centre")
    st.write("Generate a complete course design package as a ZIP file.")
    zip_bytes = build_project_zip(project)
    st.download_button("Download complete course_design_project.zip", zip_bytes, "course_design_project.zip", mime="application/zip")
    st.download_button("Download project JSON", json.dumps(project, indent=2, ensure_ascii=False).encode("utf-8"), "course_project.json", mime="application/json")


def page_audit(project: dict):
    st.header("12. Quality Audit Dashboard")
    audit = audit_project(project)
    st.metric("Overall status", audit["overall"], f"{audit['score']}%")
    st.dataframe(pd.DataFrame(audit["checks"]), use_container_width=True, hide_index=True)
    if audit["overall"] in ["Needs Revision", "Incomplete"]:
        st.warning("Improve the areas marked as Needs Revision before final institutional submission.")
    else:
        st.success("The project is reasonably ready for export. Faculty review is still recommended.")


def main():
    init_state()
    project = st.session_state.project
    with st.sidebar:
        st.image(str(APP_DIR / "assets" / "GIM_Blue_PNG_Logo.png"), use_container_width=True)
        st.title("Navigation")
        page = st.radio("Go to", [
            "Home", "Course Profile", "CLO–PLO Mapping", "Rubrics", "Quiz Generator", "Exam Generator", "PPT Generator", "Study Material", "Examples and Caselets", "Gamification", "Prompt Builder", "Export Centre", "Quality Audit"
        ])
        st.divider()
        st.caption("No API. All outputs are generated locally using templates and user inputs.")

    if page == "Home":
        page_home(project)
    elif page == "Course Profile":
        page_course_profile(project)
    elif page == "CLO–PLO Mapping":
        page_clo_plo(project)
    elif page == "Rubrics":
        page_rubrics(project)
    elif page == "Quiz Generator":
        page_quiz(project)
    elif page == "Exam Generator":
        page_exam(project)
    elif page == "PPT Generator":
        page_ppt(project)
    elif page == "Study Material":
        page_study_material(project)
    elif page == "Examples and Caselets":
        page_examples(project)
    elif page == "Gamification":
        page_gamification(project)
    elif page == "Prompt Builder":
        page_prompt_builder(project)
    elif page == "Export Centre":
        page_export(project)
    elif page == "Quality Audit":
        page_audit(project)


if __name__ == "__main__":
    main()
