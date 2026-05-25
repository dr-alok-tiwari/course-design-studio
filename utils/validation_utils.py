from __future__ import annotations


def audit_project(project: dict) -> dict:
    course = project.get('course', {})
    clos = project.get('clos', [])
    evaluations = project.get('evaluations', [])
    sessions = project.get('sessions', [])
    checks = []

    def add(name, passed, suggestion):
        checks.append({'check': name, 'status': 'Excellent' if passed else 'Needs Revision', 'suggestion': suggestion})

    add('Course basics completed', all(course.get(k) for k in ['course_title','program','term','credits','instructor']), 'Complete course title, programme, term, credits, and instructor.')
    add('CLO count suitable', 3 <= len(clos) <= 6, 'Use 3 to 6 measurable CLOs for most PGDM courses.')
    add('CLO-PLO mapping present', all(c.get('plos') for c in clos) if clos else False, 'Map every CLO to at least one PLO/CG.')
    add('Evaluation balance present', len(evaluations) >= 3, 'Include participation, quiz/assignment, mid-term/project, and end-term where applicable.')
    add('Session plan present', len(sessions) >= max(1, int(float(course.get('sessions_count', 1) or 1))//2), 'Add session-wise topics, activities, CLOs, and mode.')

    bloom_levels = [c.get('bloom','') for c in clos]
    higher = sum(('L4' in b or 'L5' in b or 'L6' in b or 'Analyze' in b or 'Evaluate' in b or 'Create' in b) for b in bloom_levels)
    add('Higher-order learning included', higher >= max(1, len(clos)//2), 'For PGDM/MBA, include enough Analyze/Evaluate/Create outcomes.')

    score = sum(1 for c in checks if c['status'] == 'Excellent') / max(1, len(checks))
    if score >= 0.85:
        overall = 'Excellent'
    elif score >= 0.65:
        overall = 'Good'
    elif score >= 0.35:
        overall = 'Needs Revision'
    else:
        overall = 'Incomplete'
    return {'overall': overall, 'score': round(score*100, 1), 'checks': checks}


def missing_inputs(project: dict) -> list[str]:
    course = project.get('course', {})
    required = ['course_title','program','academic_year','term','credits','sessions_count','instructor','description']
    missing = [k for k in required if not str(course.get(k,'')).strip()]
    if not project.get('clos'):
        missing.append('clos')
    if not project.get('sessions'):
        missing.append('session_plan')
    if not project.get('evaluations'):
        missing.append('evaluations')
    return missing
