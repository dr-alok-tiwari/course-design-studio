from __future__ import annotations


def build_prompt(project: dict, task: str) -> str:
    course = project.get('course', {})
    clos = project.get('clos', [])
    clo_text = '\n'.join([f"CLO{i+1}: {c.get('text','')} ({c.get('bloom','')}; {c.get('plos','')})" for i, c in enumerate(clos)]) or 'CLOs to be drafted.'
    return f"""Act as an OBE curriculum designer and assessment expert.

Task: {task}
Course: {course.get('course_title','[Course Title]')}
Programme/Audience: {course.get('program','[Programme]')}
Term: {course.get('term','[Term]')}
Credits: {course.get('credits','[Credits]')}
Instructor: {course.get('instructor','[Instructor]')}

CLOs:
{clo_text}

Requirements:
- Align with the selected audience level.
- Use measurable action verbs.
- Ensure CLO-PLO and assessment alignment.
- Use formal academic tone.
- Avoid fabricated institutional details.
- Provide output in editable structured format.
"""
