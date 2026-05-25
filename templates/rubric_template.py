from __future__ import annotations
from utils.latex_utils import tex


def default_descriptors(clo_text: str) -> tuple[str, str, str]:
    return (
        f"Shows limited understanding of {clo_text.lower()}; response is incomplete or weakly connected to the task.",
        f"Demonstrates adequate understanding of {clo_text.lower()} and applies it correctly to standard situations.",
        f"Demonstrates strong, integrated understanding of {clo_text.lower()} with clear judgment, depth, and actionable insight.",
    )


def generate_rubric_tex(project: dict) -> str:
    course = project.get("course", {})
    rubrics = project.get("rubrics", [])
    clos = project.get("clos", [])
    if not rubrics and clos:
        for i, clo in enumerate(clos, 1):
            below, meets, exceeds = default_descriptors(clo.get("text", "the CLO"))
            rubrics.append({"clo": f"CLO-{i}: {clo.get('text','')}", "below": below, "meets": meets, "exceeds": exceeds})
    lines = []
    a = lines.append
    a(r"\documentclass[10pt,a4paper]{article}")
    a(r"\usepackage[T1]{fontenc}")
    a(r"\usepackage[utf8]{inputenc}")
    a(r"\usepackage[margin=1in]{geometry}")
    a(r"\usepackage{lmodern,booktabs,longtable,array,colortbl,setspace,titlesec}")
    a(r"\usepackage[dvipsnames]{xcolor}")
    a(r"\usepackage{hyperref}")
    a(r"\newlength{\rubriccolwidth}")
    a(r"\setlength{\rubriccolwidth}{4.0cm}")
    a(r"\renewcommand{\arraystretch}{1.2}")
    a(r"\setlength{\tabcolsep}{6pt}")
    a(r"\newcolumntype{R}{>{\raggedright\arraybackslash}p{\rubriccolwidth}}")
    a(r"\begin{document}")
    a(r"\onehalfspacing")
    a(r"\begin{center}")
    a(r"  {\LARGE \textbf{Course Rubric}}\\[4pt]")
    a(r"  \vspace{2pt}")
    a(r"  \begin{tabular}{@{}ll@{}}")
    a(fr"    \textbf{{Course:}} & {tex(course.get('course_title','Course Title'))} \\")
    a(fr"    \textbf{{Faculty:}} & {tex(course.get('instructor','Instructor'))} \\")
    a(fr"    \textbf{{Programme:}} & {tex(course.get('program','Programme'))} \\")
    a(fr"    \textbf{{Term:}} & {tex(course.get('term',''))} \\")
    a(fr"    \textbf{{Assessment:}} & {tex(project.get('rubric_assessment','Course assessment'))} \\")
    a(r"  \end{tabular}")
    a(r"\end{center}")
    a(r"\vspace{10pt}")
    a(r"\begin{longtable}{|p{3.5cm}|R|R|R|}")
    a(r"\hline")
    a(r"\textbf{CLO / Criteria} & \textbf{Below Expectation} & \textbf{Meets Expectation} & \textbf{Exceeds Expectation} \\ \hline")
    a(r"\endfirsthead")
    a(r"\hline\textbf{CLO / Criteria} & \textbf{Below Expectation} & \textbf{Meets Expectation} & \textbf{Exceeds Expectation} \\ \hline\endhead")
    if not rubrics:
        rubrics = [{"clo":"CLO-1: To be specified","below":"Incomplete response.","meets":"Satisfactory response.","exceeds":"Strong and insightful response."}]
    for r in rubrics:
        a(fr"\textbf{{{tex(r.get('clo','Criterion'))}}} & {tex(r.get('below',''))} & {tex(r.get('meets',''))} & {tex(r.get('exceeds',''))} \\ \hline")
    a(r"\end{longtable}")
    a(r"\vspace{8pt}")
    a(r"\noindent\textbf{Faculty scoring note:} Award marks based on evidence of conceptual clarity, application, interpretation, communication, and alignment with the stated CLOs.")
    a(r"\end{document}")
    return "\n".join(lines)
