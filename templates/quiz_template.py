from __future__ import annotations
from utils.latex_utils import tex, normalize_list

QUESTION_BANK = {
    "Easy": [
        "Which statement best describes the basic idea of {topic}?",
        "Which of the following is most closely associated with {topic}?",
        "In a managerial context, {topic} is primarily used to:",
    ],
    "Moderate": [
        "A manager is using {topic} to make a decision. What should be checked first?",
        "Which interpretation of {topic} is most appropriate in the given context?",
        "Which risk is most likely if {topic} is applied without context?",
    ],
    "Difficult": [
        "A team misuses {topic} and reaches a misleading conclusion. What is the strongest critique?",
        "Which option reflects the most defensible application of {topic} in a complex decision scenario?",
        "What would be the best way to validate a decision based on {topic}?",
    ],
}

OPTIONS = [
    ["A clear definition and context-specific interpretation", "Only a visual display without explanation", "A decision based on intuition alone", "A conclusion without supporting evidence"],
    ["Use relevant data, assumptions, and limitations", "Ignore alternative explanations", "Use only the average value", "Focus only on presentation style"],
    ["It improves interpretation and decision quality", "It removes the need for judgment", "It guarantees a correct answer", "It replaces all domain expertise"],
]


def make_questions(topics: list[str], total: int, difficulty_mix: dict[str, int]) -> list[dict]:
    questions = []
    topics = topics or ["the selected concept"]
    for difficulty, count in difficulty_mix.items():
        templates = QUESTION_BANK.get(difficulty, QUESTION_BANK["Moderate"])
        for i in range(int(count)):
            topic = topics[(len(questions)) % len(topics)]
            stem = templates[i % len(templates)].format(topic=topic)
            opts = OPTIONS[len(questions) % len(OPTIONS)]
            questions.append({"stem": stem, "options": opts, "answer": "A", "difficulty": difficulty, "clo": f"CLO{(len(questions)%4)+1}"})
            if len(questions) >= total:
                return questions
    while len(questions) < total:
        topic = topics[len(questions) % len(topics)]
        questions.append({"stem": QUESTION_BANK["Moderate"][0].format(topic=topic), "options": OPTIONS[0], "answer": "A", "difficulty": "Moderate", "clo": f"CLO{(len(questions)%4)+1}"})
    return questions


def generate_quiz_tex(project: dict) -> str:
    course = project.get("course", {})
    quiz = project.get("quiz", {})
    total = int(quiz.get("total_questions", 15) or 15)
    topics = normalize_list(quiz.get("topics", course.get("course_title", "Course topic")))
    mix = quiz.get("difficulty_mix", {"Easy": 5, "Moderate": 5, "Difficult": 5})
    questions = quiz.get("questions") or make_questions(topics, total, mix)
    include_key = quiz.get("include_answer_key", True)
    lines = []
    a = lines.append
    a(r"\documentclass[11pt]{article}")
    a(r"\usepackage{geometry,graphicx,array,fancyhdr,enumitem}")
    a(r"\usepackage[table]{xcolor}")
    a(r"\usepackage{framed,lastpage,amssymb}")
    a(r"\geometry{margin=0.6in}")
    a(r"\pagestyle{fancy}\fancyhf{}")
    a(fr"\lfoot{{{tex(course.get('course_title','Course'))} --- Term {tex(course.get('term',''))}}}")
    a(r"\rfoot{Page \thepage\ of \pageref{LastPage}}")
    a(r"\renewcommand{\footrulewidth}{0.4pt}")
    a(r"\newcommand{\checkbox}{\Large$\square$}")
    a(r"\begin{document}")
    a(r"\noindent\begin{minipage}{0.15\textwidth}\includegraphics[width=\linewidth]{GIM_Blue_PNG_Logo.png}\end{minipage}\hfill")
    a(r"\begin{minipage}{0.75\textwidth}\centering\textbf{\large GOA INSTITUTE OF MANAGEMENT}\\Sanquelim Campus, Poriem, Sattari, Goa\\[4pt]\end{minipage}")
    a(r"\vspace{0.6cm}\noindent\hrule\vspace{0.3cm}")
    a(fr"\noindent\textbf{{Program:}} {tex(course.get('program','Programme'))} \hfill \textbf{{Term:}} {tex(course.get('term',''))} \\")
    a(fr"\textbf{{Course:}} {tex(course.get('course_title','Course Title'))} \hfill \textbf{{Duration:}} {tex(quiz.get('duration','15 Minutes'))} \\")
    a(fr"\textbf{{Academic Year:}} {tex(course.get('academic_year','2026--27'))} \hfill \textbf{{Maximum Marks:}} {tex(quiz.get('marks', total))} \\")
    a(fr"\textbf{{Instructor:}} {tex(course.get('instructor','Instructor'))} \hfill \textbf{{Exam Type:}} {tex(quiz.get('quiz_no','Quiz--1'))} \\")
    a(r"\textbf{Date:} \rule{3cm}{0.4pt} \\")
    a(r"\vspace{0.3cm}\noindent\hrule\vspace{0.6cm}")
    a(r"\noindent\textbf{Student Information}\par\vspace{6pt}")
    a(r"\begin{tabular}{|>{\bfseries}p{2.5cm}|p{5.5cm}|>{\bfseries}p{2.5cm}|p{5.5cm}|}\hline Roll No: & & Program: & \\ \hline Name: & & Section: & \\ \hline\end{tabular}")
    a(r"\vspace{0.8cm}\noindent\textbf{Instructions}")
    a(r"\begin{itemize}")
    a(fr"\item \textbf{{Exam Type:}} {tex(quiz.get('exam_type','Closed Book'))}.")
    a(r"\item Read all questions carefully.")
    a(r"\item Tick one correct option for each question.")
    a(fr"\item Each question carries {tex(quiz.get('marks_per_question','1'))} mark(s). Total marks: {tex(quiz.get('marks', total))}.")
    a(r"\item The quiz has sections organized by difficulty level.")
    a(r"\end{itemize}")
    a(r"\vspace{0.4cm}\noindent\hrule\vspace{0.8cm}")
    # sections by difficulty
    section_names = [("Easy", "Section A"), ("Moderate", "Section B"), ("Difficult", "Section C")]
    qno = 1
    for difficulty, sec in section_names:
        qs = [q for q in questions if q.get("difficulty") == difficulty]
        if not qs:
            continue
        a(fr"\section*{{{sec} ({tex(difficulty)} Level)}}")
        a(fr"\begin{{enumerate}}[label=\textbf{{Q\arabic*.}}, leftmargin=*, itemsep=6pt,start={qno}]")
        for q in qs:
            a(fr"\item {tex(q.get('stem','Question stem'))} \\")
            a(r"\begin{enumerate}[label=\checkbox,leftmargin=*,itemsep=1pt]")
            for opt in q.get("options", OPTIONS[0]):
                a(fr"\item {tex(opt)}")
            a(r"\end{enumerate}")
            qno += 1
        a(r"\end{enumerate}")
    a(r"\vspace{0.5cm}\noindent\textit{End of Quiz.}")
    if include_key:
        a(r"\newpage\section*{Faculty-only Answer Key and CLO Mapping}")
        a(r"\begin{tabular}{|p{1.4cm}|p{2cm}|p{2cm}|p{2cm}|}\hline\textbf{Q. No.} & \textbf{Answer} & \textbf{Difficulty} & \textbf{CLO} \\ \hline")
        for idx, q in enumerate(questions, 1):
            a(fr"Q{idx} & {tex(q.get('answer','A'))} & {tex(q.get('difficulty',''))} & {tex(q.get('clo',''))} \\ \hline")
        a(r"\end{tabular}")
    a(r"\end{document}")
    return "\n".join(lines)
