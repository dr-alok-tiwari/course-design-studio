from __future__ import annotations
from utils.latex_utils import tex, normalize_list

DOMAIN_CASES = {
    "Healthcare": [
        ("Rising Cost Without Visible Growth", "A tertiary-care hospital reports rising costs despite stable admissions. Senior management believes the increase is inevitable, while operations managers suspect internal inefficiencies."),
        ("When Dashboards Fail to Drive Action", "A hospital launches a performance dashboard, but department heads report that it does not help them decide what actions to take."),
        ("Early Warning Without Prediction Models", "A public health authority wants to reduce avoidable readmissions without advanced predictive models."),
    ],
    "Business Analytics": [
        ("Sales Growth Without Profitability", "A retail firm observes revenue growth but declining contribution margins across regions."),
        ("Dashboard Review for Senior Management", "A leadership team receives weekly dashboards but still struggles to identify action priorities."),
        ("Forecasting Demand Under Uncertainty", "An operations team must plan inventory using limited historical data and changing demand patterns."),
    ],
    "Core Management": [
        ("Strategic Decision Under Ambiguity", "A business unit must decide whether to expand a service line using incomplete market evidence."),
        ("Operational Bottleneck Analysis", "A process shows delays despite adequate staffing and resources."),
        ("Customer Experience Redesign", "Customer satisfaction is declining although service quality indicators appear stable."),
    ],
}


def generate_exam_tex(project: dict) -> str:
    course = project.get("course", {})
    exam = project.get("exam", {})
    domain = exam.get("domain", "Business Analytics")
    cases = exam.get("cases") or DOMAIN_CASES.get(domain, DOMAIN_CASES["Business Analytics"])
    marks_per_question = int(exam.get("marks_per_question", 18) or 18)
    lines = []
    a = lines.append
    a(r"\documentclass[11pt]{article}")
    a(r"\usepackage[most]{tcolorbox}")
    a(r"\usepackage{geometry,graphicx,array,arydshln,enumitem,titlesec,ragged2e,setspace}")
    a(r"\geometry{margin=1in}")
    a(r"\tcbset{examhdr/.style={enhanced,boxrule=0.4pt,colback=white,colframe=black,sharp corners,drop shadow,left=8pt,right=8pt,top=6pt,bottom=6pt}}");
    a(r"\begin{document}")
    a(r"\noindent\begin{minipage}{0.14\textwidth}\includegraphics[width=\linewidth]{GIM_Blue_PNG_Logo.png}\end{minipage}\hfill")
    a(r"\begin{minipage}{0.82\textwidth}\centering{\LARGE\bfseries GOA INSTITUTE OF MANAGEMENT\par}\vspace{2pt}\rule{0.96\linewidth}{0.4pt}\par\vspace{2pt}{\normalsize Sanquelim Campus, Poriem, Sattari, Goa\par}\end{minipage}")
    a(r"\vspace{8pt}\noindent\rule{\textwidth}{2pt}\vspace{6pt}")
    a(r"\begin{tcolorbox}[examhdr]")
    a(r"\renewcommand{\arraystretch}{1.35}\setlength{\tabcolsep}{6pt}")
    a(r"\begin{tabular}{@{}p{7.4cm} : p{6.2cm} @{}}")
    a(fr"\textbf{{Program:}} \quad {tex(course.get('program','Programme'))} & \textbf{{Exam:}} \quad {tex(exam.get('exam_type','Mid Term Examination'))} \\")
    a(fr"\textbf{{Academic Year:}} \quad {tex(course.get('academic_year','2026--27'))} & \textbf{{Weightage:}} \quad {tex(exam.get('weightage','30\\%'))} \\")
    a(fr"\textbf{{Term:}} \quad {tex(course.get('term',''))} & \textbf{{Maximum Marks:}} \quad {tex(exam.get('marks', marks_per_question*len(cases)))} \\")
    a(fr"\textbf{{Course:}} \quad {tex(course.get('course_title','Course Title'))} & \textbf{{Duration:}} \quad {tex(exam.get('duration','2 Hours'))} \\")
    a(fr"\multicolumn{{2}}{{@{{}}l}}{{\textbf{{Name of Instructor:}} \quad {tex(course.get('instructor','Instructor'))}}}")
    a(r"\end{tabular}\end{tcolorbox}")
    a(r"\vspace{6pt}\noindent\rule{\textwidth}{2pt}\vspace{6pt}")
    a(r"{\bfseries Instructions:}")
    a(r"\begin{itemize}[leftmargin=1.2cm,itemsep=4pt]")
    a(fr"\item There are \textbf{{{len(cases)} case-based questions}}. All questions are compulsory.")
    a(fr"\item Each question carries \textbf{{{marks_per_question} marks}}. Total marks = {marks_per_question*len(cases)}.")
    a(fr"\item \textbf{{Exam Type:}} {tex(exam.get('book_type','Open Book'))}.")
    a(r"\item Marks will be awarded for reasoning, interpretation, and managerial insight.")
    a(r"\end{itemize}")
    a(r"\vspace{2pt}\noindent\rule{\textwidth}{2pt}\vspace{6pt}")
    topics = normalize_list(exam.get("topics", "descriptive analytics\ndiagnostic analytics\ndecision interpretation"))
    for idx, c in enumerate(cases, 1):
        if isinstance(c, dict):
            title, context = c.get("title", f"Case {idx}"), c.get("context", "Case context to be specified.")
        else:
            title, context = c
        a(fr"\section*{{Ques. {idx}: {tex(title)} ({marks_per_question} Marks)}}")
        a(tex(context))
        a(fr"\begin{{enumerate}}[label=\textbf{{{idx}.\arabic*}},leftmargin=1.2cm]")
        a(fr"\item Using relevant analytical thinking, identify two metrics or evidence points related to {tex(topics[(idx-1)%len(topics)])}. Explain why each is relevant. [{marks_per_question//3} Marks]")
        a(fr"\item Interpret the situation for managerial decision-making. Mention one risk of relying on a single summary measure or incomplete evidence. [{marks_per_question//3} Marks]")
        a(fr"\item Suggest two practical actions and one data check for each action. Your answer must link analytics with implementation feasibility. [{marks_per_question - 2*(marks_per_question//3)} Marks]")
        a(r"\end{enumerate}")
        a(r"\vspace{2pt}\noindent\rule{\textwidth}{0.4pt}\vspace{4pt}")
    if exam.get("include_marking_scheme", True):
        a(r"\newpage\section*{Faculty-only Marking Guide}")
        a(r"\begin{itemize}")
        a(r"\item Conceptual clarity and correct use of analytical terminology: 25\%")
        a(r"\item Quality of interpretation and evidence-based reasoning: 35\%")
        a(r"\item Managerial relevance, feasibility, and action orientation: 30\%")
        a(r"\item Structure, clarity, and communication: 10\%")
        a(r"\end{itemize}")
    a(r"\vfill\begin{center}\textbf{--- End of Question Paper ---}\end{center}")
    a(r"\end{document}")
    return "\n".join(lines)
