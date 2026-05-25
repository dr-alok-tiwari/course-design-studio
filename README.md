# Course Design and Development Studio

A complete offline/no-API Streamlit app for designing course profiles, CLO-PLO mappings, rubrics, quizzes, exam papers, classroom PPT outlines, study material, examples, caselets, and gamification plans.

## What this app does

- Builds a course profile in a GIM-style LaTeX format.
- Creates CLO-PLO/AoL mapping tables.
- Generates three-level course rubrics.
- Generates editable quiz papers with difficulty levels and faculty answer keys.
- Generates case-based exam papers with marking guides.
- Creates classroom PPT outlines and downloadable `.pptx` slides.
- Generates student-friendly study material as `.docx`.
- Suggests examples, caselets, and gamified classroom activities.
- Exports the complete project as a structured ZIP folder.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Folder structure

```text
course_design_studio/
├── app.py
├── requirements.txt
├── README.md
├── assets/
├── data/
├── reference_templates/
├── templates/
├── utils/
└── outputs/
```

## Important note about the logo

The included `assets/GIM_Blue_PNG_Logo.png` is a placeholder generated only to keep LaTeX/PPT workflows functional. Replace it with the official GIM logo before institutional use.

## Template references

The `reference_templates/` folder contains the attached LaTeX files used as structural references:

- Course profile/course outline
- MLOps rubric
- CLO mapping
- Mid-term exam paper
- Quiz paper

## Customization

Edit the Python files inside `templates/` to change document formats. Edit JSON files in `data/` to change default PLOs, Bloom levels, and audience profiles.

## No API policy

This app does not call OpenAI, Claude, Gemini, or any external model API. It uses local rule-based templates and user inputs. Generated text should be reviewed by the faculty member before submission.
