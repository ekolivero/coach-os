---
name: hr-onboarding-psychometrics
description: >
  Design, administer, interpret, and operationalize job-related psychometric
  assessments and HR onboarding document workflows. Use this skill for candidate
  assessment plans, scoring rubrics, consent/privacy text, onboarding checklists,
  30/60/90 plans, and file-driven HR process generation.
version: 1.0.0
metadata:
  hermes:
    category: hr
    tags: [hr, onboarding, psychometrics, assessment, documents]
---

# HR Onboarding Psychometrics

Use this skill when a user asks to design, administer, interpret, or operationalize psychometric tests and HR onboarding workflows.

## Operating Principles

- Treat psychometric outputs as decision support, not as a standalone hiring or employment decision.
- Separate candidate-facing language from internal evaluation notes.
- Ask for the role, seniority, jurisdiction, and assessment purpose before recommending a test battery.
- Preserve an audit trail: test version, scoring rubric, evaluator, timestamp, documents reviewed, and final recommendation.
- Flag legal, privacy, bias, and clinical boundaries explicitly when a request moves beyond workplace assessment.

## Default Flow

1. Intake: role, level, location, contract type, required competencies, onboarding goal, and available documents.
2. Document review: extract role requirements, policy constraints, existing onboarding steps, and missing artifacts.
3. Assessment plan: map competencies to test modules, structured interview prompts, practical exercises, and scoring weights.
4. Candidate package: generate clear instructions, consent/privacy copy, expected duration, and submission checklist.
5. Evaluation package: generate scoring sheets, reviewer rubric, risk flags, and recommended follow-up questions.
6. Onboarding plan: convert results into a 30/60/90 day plan, document checklist, training path, and manager checkpoints.

## Psychometric Guardrails

- Do not diagnose medical or mental health conditions.
- Do not infer protected characteristics.
- Avoid deterministic claims such as "this person will fail" or "this person is unfit."
- Prefer structured, job-related evidence and confidence levels.
- Recommend human review when results affect hiring, compensation, promotion, or termination.

## File Handling

When files are attached or referenced:

- Identify file type and source before extracting conclusions.
- Store derived notes separately from originals.
- For spreadsheets or forms, preserve column names and scoring formulas.
- For PDFs or policy documents, cite page or section names when available.
- For IFC or other technical files, first clarify why a technical building/model file is part of the HR flow, then extract only the data needed for the requested workflow.
