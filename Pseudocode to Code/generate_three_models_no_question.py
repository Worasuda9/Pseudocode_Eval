

import argparse
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# Settings


SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_FILE = SCRIPT_DIR / "unclear.json"

MODELS = {
    "GPT": "gpt-5.6-luna",  
    "Claude": "anthropic/claude-haiku-4.5",
    "Gemini": "google/gemini-3.1-flash-lite",
}

OUTPUT_FILES = {
    "GPT": SCRIPT_DIR / "unclear_gpt.json",
    "Claude": SCRIPT_DIR / "unclear_claude.json",
    "Gemini": SCRIPT_DIR / "unclear_gemini.json",
}

RETRIES = 3
REQUEST_DELAY_SECONDS = 0.5


# Load API keys from .env


load_dotenv(dotenv_path=SCRIPT_DIR / ".env")


def create_clients(selected_models):
    clients = {}
    if "GPT" in selected_models:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in .env")
        clients["GPT"] = OpenAI(api_key=api_key, timeout=120.0, max_retries=0)

    if "Claude" in selected_models or "Gemini" in selected_models:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in .env")
        router_client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            timeout=120.0,
            max_retries=0,
        )
        if "Claude" in selected_models:
            clients["Claude"] = router_client
        if "Gemini" in selected_models:
            clients["Gemini"] = router_client
    return clients


SYSTEM_PROMPT = (
     "You are an expert Python programmer. "
    "Convert the given pseudocode into Python 3 code. "

    "Output only Python code. Do not include explanations, "
    "markdown fences, comments, or any text outside the code. "

    "Follow the pseudocode closely and preserve its main logic. "

    "Do not invent implementation details unless necessary. "

    "Avoid unnecessary optimization, refactoring, or restructuring. "

    "Keep the original step-by-step structure as much as possible."
)

def normalize_pseudocode(value):
    if isinstance(value, list):
        return "\n".join(str(line).strip() for line in value)
    if isinstance(value, str):
        return value.strip()
    return ""


def strip_markdown_fences(code):
    code = code.strip()
    match = re.fullmatch(r"```(?:python|py)?\s*\n(.*?)\n```\s*", code, flags=re.I | re.S)
    if match:
        return match.group(1).strip()
    return code


def generate_code(pseudocode, model_name, client):
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"STUDENT PSEUDOCODE:\n{pseudocode}\n\n"
                    "Convert this pseudocode into Python code."
                ),
            },
        ],
    )
    code = response.choices[0].message.content
    if not isinstance(code, str) or not code.strip():
        raise ValueError(f"Model {model_name} returned empty content")
    code = strip_markdown_fences(code)
    if not code:
        raise ValueError(f"Model {model_name} returned no Python code")
    return code


def generate_with_retry(pseudocode, model_name, client):
    for attempt in range(1, RETRIES + 1):
        try:
            return generate_code(pseudocode, model_name, client)
        except Exception as exc:
            print(f"  Attempt {attempt}/{RETRIES} failed: {exc}")
            if attempt == RETRIES:
                raise
            time.sleep(2 * attempt)


def save_json_atomic(filepath, records):
    """Write a complete valid JSON file, then replace the destination."""
    temporary = filepath.with_suffix(filepath.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    os.replace(temporary, filepath)


def run_model(label, model_name, client, data, limit=None):
    output_file = OUTPUT_FILES[label]
    existing = {}
    if output_file.exists():
        with output_file.open("r", encoding="utf-8") as f:
            saved = json.load(f)
        if not isinstance(saved, list):
            raise ValueError(f"Existing output is not a JSON list: {output_file}")
        for item in saved:
            uid = str(item["User ID"]).strip()
            if uid in existing:
                raise ValueError(f"Duplicate User ID {uid} in {output_file}")
            existing[uid] = item

    
    results_by_id = dict(existing)
    processed = 0
    for index, item in enumerate(data, 1):
        if limit is not None and processed >= limit:
            break
        user_id = item["User ID"]
        key = str(user_id).strip()  
        previous = existing.get(key)
        if previous and previous.get("Pseudocode to Code"):
            continue
        pseudocode = normalize_pseudocode(item.get("Pseudocode", ""))
        print(f"[{label}] {index}/{len(data)} | User ID: {key}")
        code = ""
        if pseudocode:
            try:
                code = generate_with_retry(pseudocode, model_name, client)
            except Exception as exc:
                print(f"  FAILED User ID {key}: {exc}")
        else:
            print("  Empty pseudocode (no API call)")

        results_by_id[key] = {
            "User ID": user_id,
            "Pseudocode to Code": code.splitlines(),
        }
        
        ordered = [results_by_id[str(d["User ID"]).strip()] for d in data
                   if str(d["User ID"]).strip() in results_by_id]
        save_json_atomic(output_file, ordered)
        processed += 1
        if pseudocode:
            time.sleep(REQUEST_DELAY_SECONDS)

    success = sum(bool(v.get("Pseudocode to Code")) for v in results_by_id.values())
    print(f"[{label}] Saved: {output_file.name} | successful records: {success} | new attempts: {processed}")


def main():
    parser = argparse.ArgumentParser(description="Generate code with GPT, Claude and Gemini without question context")
    parser.add_argument("--models", nargs="+", choices=list(MODELS), default=list(MODELS),
                        help="Choose GPT, Claude, Gemini or all (default: all)")
    parser.add_argument("--limit", type=int, default=None,
                        help="Maximum NEW pseudocodes to attempt per model, for a pilot run")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input JSON not found: {INPUT_FILE}")
    with INPUT_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("Input JSON must be a list of student records")
    ids = [str(row["User ID"]).strip() for row in data]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate User ID found in input JSON")

    clients = create_clients(args.models)
    print(f"Loaded {len(data)} student pseudocodes")
    for label in args.models:
        print(f"\n=== {label}: {MODELS[label]} ===")
        run_model(label, MODELS[label], clients[label], data, args.limit)
    print("\nFinished.")


if __name__ == "__main__":
    main()
