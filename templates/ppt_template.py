from __future__ import annotations
from utils.latex_utils import normalize_list


def generate_slide_outline(project: dict, topic: str | None = None, slide_count: int = 12) -> list[dict]:
    course = project.get("course", {})
    topic = topic or course.get("course_title", "Selected Topic")
    audience = course.get("program", "PGDM")
    outcomes = [c.get("text", "Apply the concept") for c in project.get("clos", [])[:3]] or ["Explain the concept", "Apply the concept", "Interpret managerial implications"]
    slide_count = max(6, int(slide_count or 12))
    base = [
        ("Opening Hook", f"Why {topic} matters for {audience} learners", "Use a short managerial dilemma or poll."),
        ("Learning Outcomes", "What learners should be able to do by the end", "; ".join(outcomes)),
        ("Concept Foundation", f"Define {topic} in simple terms", "Avoid jargon; connect to a familiar decision."),
        ("Core Framework", f"A practical framework for using {topic}", "Show 3-5 steps or dimensions."),
        ("Worked Example", f"Apply {topic} to a realistic case", "Use business/healthcare example based on audience."),
        ("Common Mistakes", "Where learners often go wrong", "Include misconception, consequence, and fix."),
        ("Class Activity", "Small-group application task", "Teams analyse a scenario and present one decision."),
        ("Discussion Prompt", "Interpretation and trade-offs", "What evidence would change your decision?"),
        ("Assessment Link", "How this appears in quiz/exam/project", "Map to CLOs and rubrics."),
        ("Summary", "Key takeaways", "Three things to remember."),
        ("Exit Ticket", "One-minute reflection", "Ask students to write one application and one doubt."),
        ("Further Reading", "Suggested resources", "Add book/article/tool links.")
    ]
    slides = []
    for i in range(slide_count):
        title, content, notes = base[i % len(base)]
        slides.append({
            "slide_no": i + 1,
            "title": title,
            "content": content,
            "speaker_notes": notes,
            "activity": "Think-pair-share" if i in [0, 6, 10] else "Instructor-led explanation",
            "visual": "Diagram, table, or simple dashboard mock-up",
            "time": "5--7 minutes"
        })
    return slides


def outline_to_markdown(slides: list[dict]) -> str:
    chunks = ["# Classroom PPT Outline\n"]
    for s in slides:
        chunks.append(f"## Slide {s['slide_no']}: {s['title']}\n")
        chunks.append(f"**Content:** {s['content']}\n\n")
        chunks.append(f"**Speaker notes:** {s['speaker_notes']}\n\n")
        chunks.append(f"**Activity:** {s['activity']}\n\n")
        chunks.append(f"**Visual suggestion:** {s['visual']}\n\n")
        chunks.append(f"**Timing:** {s['time']}\n")
    return "\n".join(chunks)
