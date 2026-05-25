from __future__ import annotations
from utils.latex_utils import tex


def generate_clo_plo_tex(project: dict) -> str:
    course = project.get("course", {})
    mappings = project.get("clo_mappings", [])
    clos = project.get("clos", [])
    if not mappings and clos:
        for i, clo in enumerate(clos, 1):
            mappings.append({
                "q_no": f"{i}",
                "task": f"Task {i}",
                "clo": f"CLO{i} – {clo.get('text','')}",
                "plo": clo.get("plos", "To be mapped"),
                "traits": "Conceptual clarity, application, interpretation, and communication",
                "remark": "---",
            })
    lines = []
    a = lines.append
    a(r"\documentclass[10pt]{article}")
    a(r"\usepackage{geometry,array,tcolorbox,setspace,enumitem,graphicx}")
    a(r"\usepackage[table]{xcolor}")
    a(r"\usepackage{longtable}")
    a(r"\geometry{margin=1in}")
    a(r"\begin{document}")
    a(r"\begin{center}")
    a(r"    \LARGE \textbf{COURSE EVALUATION PLAN FOR AOL}")
    a(r"\end{center}")
    a(r"\vspace{0.4cm}")
    a(r"\noindent")
    a(r"\begin{tabular}{p{7cm} p{8cm}}")
    a(fr"\textbf{{Course:}} {tex(course.get('course_title','Course Title'))} & \textbf{{Faculty:}} {tex(course.get('instructor','Instructor'))} \\[8pt]")
    a(fr"\textbf{{Programme:}} {tex(course.get('program','Programme'))} & \textbf{{Term:}} {tex(course.get('term',''))} \\[8pt]")
    a(fr"\textbf{{Evaluation Component:}} {tex(project.get('mapping_component','Assessment / Examination'))} & \textbf{{Academic Year:}} {tex(course.get('academic_year','2026--27'))} \\")
    a(r"\end{tabular}")
    a(r"\vspace{0.8cm}")
    a(fr"\noindent\textbf{{For {tex(project.get('mapping_component','Assessment'))} (Total Marks: {tex(project.get('mapping_marks','To be specified'))}, Duration: {tex(project.get('mapping_duration','To be specified'))})}}")
    a(r"\vspace{0.4cm}")
    a(r"\resizebox{\textwidth}{!}{%")
    a(r"\begin{tabular}{|p{1.2cm}|p{1.8cm}|p{4.6cm}|p{4.2cm}|p{4.8cm}|p{1.4cm}|}")
    a(r"\hline")
    a(r"\textbf{Q. No.} & \textbf{Task} & \textbf{CLO being evaluated} & \textbf{PLO linked to CLO} & \textbf{Traits being evaluated} & \textbf{Remark} \\ \hline")
    if not mappings:
        mappings = [{"q_no":"1","task":"1.1","clo":"CLO1 – To be specified","plo":"To be mapped","traits":"Conceptual clarity and application","remark":"---"}]
    for m in mappings:
        a(fr"{tex(m.get('q_no',''))} & {tex(m.get('task',''))} & {tex(m.get('clo',''))} & {tex(m.get('plo',''))} & {tex(m.get('traits',''))} & {tex(m.get('remark','---'))} \\ \hline")
    a(r"\end{tabular}%")
    a(r"}")
    a(r"\vfill\begin{center}\textit{--- End of Document ---}\end{center}")
    a(r"\end{document}")
    return "\n".join(lines)
