import os, requests
from dotenv import load_dotenv
load_dotenv()

def run_prompt(prompt, sample_input):
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}", "Content-Type": "application/json"},
        json={"model": "openai/gpt-4o-mini", "messages": [
            {"role": "system", "content": prompt},
            {"role": "user", "content": sample_input}
        ], "temperature": 0.2}
    )
    data = resp.json()
    if "choices" not in data:
        return f"API Error: {data}"
    return data["choices"][0]["message"]["content"]
