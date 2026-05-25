from __future__ import annotations
from io import BytesIO


def build_docx(title: str, sections: list[tuple[str, str]]) -> bytes:
    """Create a simple DOCX from section tuples. Requires python-docx."""
    from docx import Document
    from docx.shared import Pt
    document = Document()
    styles = document.styles
    styles['Normal'].font.name = 'Aptos'
    styles['Normal'].font.size = Pt(10.5)
    document.add_heading(title, 0)
    for heading, body in sections:
        document.add_heading(heading, level=1)
        for para in str(body).split('\n'):
            if para.strip():
                document.add_paragraph(para.strip())
    bio = BytesIO()
    document.save(bio)
    return bio.getvalue()


def study_material_sections(project: dict, topic: str) -> list[tuple[str, str]]:
    audience = project.get('course', {}).get('program', 'PGDM')
    return [
        ('Concept explanation', f'{topic} can be understood as a structured way to improve interpretation and decision quality for {audience} learners.'),
        ('Why it matters', 'The concept matters because managers rarely need analysis in isolation; they need defensible interpretation, action, and communication.'),
        ('Simple example', f'Consider a classroom case where students must apply {topic} to choose between two alternatives using limited evidence.'),
        ('Business / healthcare example', f'For {audience}, the same idea may be framed through dashboards, patient wait time, sales conversion, operational bottlenecks, or resource planning.'),
        ('Common mistakes', 'Students often confuse description with interpretation, use averages without checking variation, or recommend action without evidence.'),
        ('Mini case', f'A manager receives incomplete data related to {topic}. Students must identify what is known, what is missing, and what decision is still possible.'),
        ('Reflection questions', '1. What assumption are you making?\n2. What evidence would change your decision?\n3. How would you explain this to a non-technical stakeholder?'),
        ('Summary box', f'Use {topic} to connect evidence, interpretation, decision, and action.'),
    ]
