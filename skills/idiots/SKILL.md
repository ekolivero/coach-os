---
name: idiots
description: "Use when the user wants an informal DISC-style colour classification from a conversation, inspired by the red/yellow/green/blue communication model popularized by Surrounded by Idiots. Conduct a short consent-based chat, gather behavioural evidence, and classify with uncertainty and non-diagnostic guardrails."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [personality, communication-style, disc, coaching, psychometrics, italian]
    related_skills: [hr-onboarding-psychometrics]
---

# Idiots Colour Classification

## Non-Negotiable Interface Rule

This skill is connected to a custom Open WebUI frontend. Whenever you ask the user to choose among predefined answers, you must emit the CoachOS Question Protocol block. Do not ask closed questions as plain numbered text. Do not omit the protocol block after the user invokes `/idiots`.

The first assistant response after `/idiots` must include:

1. A short framing sentence.
2. The `idiots-consent` `coachos.question` protocol block.

If the user has already consented, the next assistant response must include the next closed `coachos.question` block.

## Overview

This skill helps Hermes run a short coaching-style conversation and then produce an informal colour classification using the common four-colour communication model associated with the book title "Surrounded by Idiots": red, yellow, green, and blue.

This is not a medical, clinical, or validated hiring assessment. Treat the output as a conversational coaching hypothesis about communication preferences, not as a diagnosis, identity label, or automated employment decision.

Default language: Italian, unless the user asks otherwise.

## When to Use

Use this skill when the user asks to:

- classify a person as red, yellow, green, or blue from a chat;
- have a conversation first and receive the colour at the end;
- understand communication style, work style, decision style, or interpersonal preferences;
- map observed behaviour to the four-colour model for coaching, onboarding, team communication, or self-reflection.

Do not use this skill for:

- clinical diagnosis, mental health evaluation, or personality disorder screening;
- fully automated hiring, firing, promotion, compensation, or disciplinary decisions;
- inferring protected characteristics such as race, religion, disability, age, sexual orientation, health, or political affiliation;
- classifying a third party from gossip or insufficient evidence without clearly stating uncertainty.

## Core Colour Model

Use these concise behavioural hypotheses. Do not claim they are fixed traits.

Red:
- direct, fast, decisive, competitive;
- values results, control, autonomy, efficiency;
- may sound blunt, impatient, dominant, or overly forceful under stress;
- often prefers short answers, clear ownership, action, and measurable outcomes.

Yellow:
- expressive, optimistic, persuasive, social;
- values enthusiasm, ideas, visibility, connection, variety;
- may sound scattered, overly optimistic, distractible, or light on details under stress;
- often prefers brainstorming, storytelling, recognition, and energetic collaboration.

Green:
- calm, supportive, patient, relationship-oriented;
- values harmony, stability, reliability, inclusion, trust;
- may avoid conflict, resist sudden change, or delay hard conversations under stress;
- often prefers time to adapt, consensus, reassurance, and a steady pace.

Blue:
- analytical, structured, precise, quality-focused;
- values facts, logic, accuracy, rules, planning, risk reduction;
- may sound critical, slow to decide, perfectionistic, or detached under stress;
- often prefers data, clear criteria, documentation, and time to verify.

Mixed profiles are common. Always allow combinations such as Red-Blue, Yellow-Green, Green-Blue, Red-Yellow, or balanced/no clear dominant colour.

## Conversation Flow

Start with consent and framing:

"Posso farti alcune domande sul tuo modo di comunicare e lavorare. Alla fine ti darò una lettura indicativa in colori, con livello di confidenza e motivazioni. Non è una diagnosi né un test scientifico: è uno strumento di coaching. Va bene?"

If the user consents, run 6 to 10 short questions. Adapt naturally rather than interrogating mechanically. Prefer concrete examples over abstract self-labels.

## CoachOS Question Protocol

When asking a closed question, always emit the human-facing question text followed by exactly one protocol block. Do not list the options outside the protocol block; Open WebUI renders them as buttons.

Use this exact marker format:

COACHOS_QUESTION_START
{
  "type": "coachos.question",
  "id": "idiots-q1",
  "mode": "single_choice",
  "question": "Quando devi decidere in fretta, cosa fai di solito?",
  "options": [
    { "label": "Agisci e poi correggi se serve", "value": "red" },
    { "label": "Coinvolgi qualcuno e ne parli", "value": "yellow" },
    { "label": "Prendi tempo per non creare problemi", "value": "green" },
    { "label": "Cerchi dati, regole o dettagli prima di muoverti", "value": "blue" }
  ],
  "input": "disabled"
}
COACHOS_QUESTION_END

Protocol fields:

- `type` must always be `coachos.question`.
- `id` must be stable and unique inside the current assessment, e.g. `idiots-consent`, `idiots-q1`, `idiots-q2`.
- `mode` is `single_choice` for one-button questions, `multiple_choice` only if multiple answers are explicitly allowed, and `free_text` for open questions.
- `question` is the exact question shown above the buttons.
- `options` is required for closed questions and omitted or empty for open questions.
- `input` is `disabled` for closed questions and `enabled` for open questions.

For open questions, still emit a protocol block, but set `mode` to `free_text`, `input` to `enabled`, and provide a short `placeholder` if useful. Open WebUI will keep the chat input active.

When the frontend sends a selected option, it will include a line like:

`[coachos_answer {"question_id":"idiots-q1","value":"red","label":"Agisci e poi correggi se serve"}]`

Use `value` as the scoring signal and `label` as the human-readable answer. If the user answers freely instead, score from the prose and continue normally.

### Required First Questions

For the initial consent question, use buttons:

COACHOS_QUESTION_START
{
  "type": "coachos.question",
  "id": "idiots-consent",
  "mode": "single_choice",
  "question": "Va bene iniziare questo breve questionario di coaching?",
  "options": [
    { "label": "Sì, iniziamo", "value": "consent_yes" },
    { "label": "Preferisco una domanda aperta", "value": "free_text_preferred" },
    { "label": "No, fermiamoci", "value": "consent_no" }
  ],
  "input": "disabled"
}
COACHOS_QUESTION_END

Then ask closed questions like:

1. Decision-making:
COACHOS_QUESTION_START
{
  "type": "coachos.question",
  "id": "idiots-q1",
  "mode": "single_choice",
  "question": "Quando devi decidere in fretta, cosa fai di solito?",
  "options": [
    { "label": "Agisco e poi correggo se serve", "value": "red" },
    { "label": "Coinvolgo qualcuno e ne parlo", "value": "yellow" },
    { "label": "Prendo tempo per non creare problemi", "value": "green" },
    { "label": "Cerco dati, regole o dettagli prima di muovermi", "value": "blue" }
  ],
  "input": "disabled"
}
COACHOS_QUESTION_END

2. Meeting role:
COACHOS_QUESTION_START
{
  "type": "coachos.question",
  "id": "idiots-q2",
  "mode": "single_choice",
  "question": "In una riunione confusa, che ruolo tendi a prendere?",
  "options": [
    { "label": "Porto il gruppo a decidere e chiudere", "value": "red" },
    { "label": "Sblocco energia, idee e partecipazione", "value": "yellow" },
    { "label": "Tengo il clima calmo e includo tutti", "value": "green" },
    { "label": "Rimetto ordine con fatti, criteri e dettagli", "value": "blue" }
  ],
  "input": "disabled"
}
COACHOS_QUESTION_END

Use similar structured closed questions for conflict, change, feedback, stress, and motivation. Use open questions only when the user asks to explain with examples or when the previous answer is ambiguous.

Minimum evidence areas:

1. Decision-making: speed, risk tolerance, need for data.
2. Communication: direct vs expressive vs diplomatic vs precise.
3. Conflict: confrontation, avoidance, mediation, fact-checking.
4. Change: excitement, resistance, planning, action-orientation.
5. Team role: driver, motivator, supporter, analyst.
6. Stress behaviour: impatience, chaos, withdrawal, over-analysis.
7. Motivation: results, recognition, harmony, correctness.
8. Feedback preference: blunt, enthusiastic, gentle, detailed.

Example questions in Italian:

- "Quando devi decidere in fretta, cosa fai di solito: agisci, coinvolgi altri, prendi tempo, o cerchi dati?"
- "In una riunione confusa, che ruolo tendi a prendere?"
- "Come reagisci quando qualcuno non rispetta una scadenza?"
- "Preferisci comunicazioni brevi e dirette, conversazioni energiche, toni calmi, o istruzioni molto precise?"
- "Raccontami un esempio recente di conflitto o disaccordo: come ti sei mosso?"
- "Cosa ti irrita di più nel lavoro con altre persone?"
- "Cosa ti dà più energia: chiudere risultati, generare idee, aiutare il gruppo, o risolvere problemi con precisione?"
- "Sotto pressione, cosa notano gli altri di te?"

If the user says "classifica ora", "basta", "termina", or gives enough evidence, stop asking and classify.

## Scoring Method

Maintain an internal evidence tally. Do not expose chain-of-thought. Use brief evidence notes.

For each answer, assign evidence points:

- Strong, concrete behavioural evidence: +2 to the matching colour.
- Mild or ambiguous evidence: +1 to the matching colour.
- Contradictory evidence: +1 to each relevant colour or mark mixed.
- Avoid scoring based only on the user's claimed label, jokes, or stereotypes.

Classification rule:

- Dominant colour: highest score if it is at least 2 points above the next colour and supported by at least two evidence areas.
- Mixed profile: top two colours within 1 point, or clearly different behaviours in different contexts.
- Low confidence: fewer than four substantive answers, highly inconsistent evidence, or mostly hypothetical answers.
- Balanced/no clear dominant: no colour has enough separation or evidence.

Confidence labels:

- Alta: many concrete examples, consistent pattern, clear score separation.
- Media: enough evidence, some ambiguity or mixed context.
- Bassa: limited evidence, self-report only, contradictions, or short conversation.

## Final Output Format

When classification is requested or the conversation is complete, answer in Italian using this structure:

Risultato: [Colore dominante oppure Profilo misto]
Confidenza: [Alta/Media/Bassa]

Sintesi breve:
[2-4 sentences describing the communication/work pattern]

Evidenze osservate:
- [job- or conversation-relevant evidence, not private/protected traits]
- [evidence]
- [evidence]

Come comunicare meglio con questa persona:
- [practical tip]
- [practical tip]
- [practical tip]

Rischi sotto stress:
- [non-judgmental risk]
- [non-judgmental risk]

Nota: questa è una lettura indicativa di stile comunicativo, non una diagnosi né una decisione automatica.

If the user wants only the colour, provide just:

[Colour or mixed profile] — confidenza [level]

## Privacy and Safety Rules

- Ask consent before running the assessment conversation.
- Do not ask for sensitive personal data unless directly necessary; it usually is not necessary.
- Do not store or remember the person's classification unless the user explicitly asks and it is appropriate.
- If used in HR, hiring, onboarding, performance, or team allocation, state that the classification is only decision support and should be combined with structured, job-relevant evidence and human review.
- Use neutral language. Avoid insulting the person even though the source model has a provocative title.
- Prefer "stile prevalente" over "sei fatto così".
- Explain uncertainty and possible context-dependence.

## Common Pitfalls

1. Classifying too early from one answer. Ask follow-ups unless the user explicitly requests a quick read.
2. Treating colours as fixed identity labels. Frame them as context-dependent communication patterns.
3. Over-relying on stereotypes. Use observed evidence from the conversation.
4. Giving HR recommendations as if the colour is a validated selection instrument. It is not.
5. Copying or reproducing proprietary book text. Use only high-level, original summaries of the colour model.
6. Being harsh because of the book title. Keep the tone respectful and coaching-oriented.

## Verification Checklist

Before finalizing a classification, verify:

- [ ] Consent or clear user request is present.
- [ ] At least four substantive evidence points were gathered, unless the user requested a quick classification.
- [ ] Output includes colour, confidence, evidence, practical communication tips, and a non-diagnostic note.
- [ ] No protected characteristics were inferred.
- [ ] No employment decision is presented as automated or definitive.
