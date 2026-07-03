# Prompt Doctor — Spec

## Goal
5-level Streamlit app where users write prompts that get graded by an AI examiner (another prompt). Pass a level → harder version unlocks.

## Core Loop
1. Pick domain (legal, healthcare, etc.)
2. Read level task + sample input
3. Write a prompt
4. Examiner grades it (principles ✓/✗, quotes weak spots, asks 1 question)
5. Revise until pass → next level

## 5 Levels
| # | Name | Technique | Pass Condition |
|---|------|-----------|---------------|
| 1 | Basic | Role + clear instruction | On-task, correct output |
| 2 | Structured | Output schema/JSON | Valid JSON matching schema |
| 3 | Few-shot | Worked examples | Nails previously-failing case |
| 4 | Reasoning | Chain-of-thought | Edge cases solved with visible reasoning |
| 5 | Robust | Defensive constraints | Survives messy/adversarial input |

## Provided Scaffold (`prompt_doctor/`)
- `app.py` — Streamlit shell (2-panel layout)
- `levels.py` — 5 level definitions + sample inputs
- `runner.py` — Runs student prompt on sample input
- `examiner.py` — **YOU BUILD**: examiner prompt + grading call + JSON parsing
- `.env` — `OPENROUTER_API_KEY=...`

## What You Build
1. **Examiner prompt** (system prompt in `examiner.py`) — encodes Role, Scope, Evidence, Coaching, Reasoning, Structured output
2. **Grading call** via OpenRouter (pin 1 judge model)
3. **JSON verdict parsing** → app renders ✓/✗ panel

## Examiner Verdict Schema
```json
{
  "level": 2,
  "principles": [
    {
      "name": "output_format",
      "pass": false,
      "weakness": "no schema given",
      "question": "What exact fields and types?"
    }
  ],
  "ran_ok": true,
  "verdict": "revise"
}
```

## Key Rule
Examiner never writes/rewrites the prompt. Diagnoses only. Fix always written by user.

## Success by 3:00
- Clear Levels 1–3
- Clean JSON verdict every run
- One prompt per cleared level