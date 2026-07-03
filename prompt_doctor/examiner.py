import os, requests, json, re

PRINCIPLE_DEFINITIONS = {
    "role": "Pass if the prompt tells the AI what role/persona to act as (e.g. contains 'You are a...'). Any reasonable role counts — don't require a specific wording.",
    "clear_instruction": "Pass if the prompt explicitly names the specific things the AI must identify or produce (e.g. names 'issue' and 'priority' as things to extract). Do NOT fail this for prose style, phrasing, or lack of polish — only fail if a required thing to extract/produce is not named at all.",
    "output_format": "Pass if the prompt specifies the output structure/schema required by the task (e.g. field names, JSON shape) and it matches what the task asks for.",
    "few_shot": "Pass if the prompt includes at least two worked examples that demonstrate the input -> output mapping.",
    "reasoning": "Pass if the prompt explicitly instructs the model to reason step by step (chain-of-thought) before giving its final answer.",
    "defensive": "Pass if the prompt anticipates messy, ambiguous, or adversarial input (typos, missing fields, extra text) and tells the model how to handle it.",
}

EXAMINER_SYSTEM = """You are a fair, calibrated prompt-engineering examiner for LEVEL {level} (1=easiest, 5=hardest). Grade STUDENT_PROMPT written for this TASK: {task}

Judge ONLY these principles, each defined precisely below:
{principle_defs}

Rules: 1) Judge each principle strictly against its pass/fail definition above — do NOT invent extra requirements beyond the definition, and do NOT fail a principle over prose style or word choice if the substance is clearly present. When in doubt about a substantively-met principle, pass it. 2) Use MODEL_OUTPUT only as evidence of whether the prompt actually accomplished TASK. 3) For each failed principle, quote the exact weak phrase from STUDENT_PROMPT or name what's concretely missing — not a stylistic preference. 4) Ask ONE pointed question per gap. 5) NEVER write or rewrite the prompt. 6) Reason step by step, THEN on the FINAL line output ONLY this JSON with no other text: {{"level":{level},"principles":[{{"name":"...","pass":true/false,"weakness":"...","question":"..."}}],"ran_ok":true,"verdict":"pass"/"revise"}}"""

def grade(level, principles, task, student_prompt, sample_input, model_output):
    principle_defs = "\n".join(f"- {p}: {PRINCIPLE_DEFINITIONS.get(p, '(no definition)')}" for p in principles)
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}", "Content-Type": "application/json"},
        json={"model": "openai/gpt-4o-mini", "messages": [
            {"role": "system", "content": EXAMINER_SYSTEM.format(level=level, task=task, principle_defs=principle_defs)},
            {"role": "user", "content": f"STUDENT_PROMPT:\n{student_prompt}\n\nSAMPLE_INPUT:\n{sample_input}\n\nMODEL_OUTPUT:\n{model_output}"}
        ], "temperature": 0}
    )
    data = resp.json()
    if "choices" not in data:
        return {"level": level, "principles": [], "ran_ok": False, "verdict": "revise"}
    text = data["choices"][0]["message"]["content"]
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if not match:
        return {"level": level, "principles": [], "ran_ok": False, "verdict": "revise"}
    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return {"level": level, "principles": [], "ran_ok": False, "verdict": "revise"}