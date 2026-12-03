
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
INPUT_FILE = SCRIPT_DIR / "itds120-mid-q4_checked.json"

MODELS = {
    "GPT": "gpt-5.6-luna",
    "Claude": "anthropic/claude-haiku-4.5",
    "Gemini": "google/gemini-3.1-flash-lite",
}


OUTPUT_FILES = {
    "GPT": SCRIPT_DIR / "itds120-mid-q4_with_question_gpt.json",
    "Claude": SCRIPT_DIR / "itds120-mid-q4_with_question_claude.json",
    "Gemini": SCRIPT_DIR / "itds120-mid-q4_with_question_gemini.json",
}

RETRIES = 3
REQUEST_DELAY_SECONDS = 0.5


load_dotenv(dotenv_path=SCRIPT_DIR / ".env")


def create_clients(selected_models):
    clients = {}

    if "GPT" in selected_models:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in .env (required for GPT)")
        clients["GPT"] = OpenAI(api_key=api_key, timeout=120.0, max_retries=0)

    if "Claude" in selected_models or "Gemini" in selected_models:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in .env (required for Claude/Gemini)")
        router = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            timeout=120.0,
            max_retries=0,
        )
        if "Claude" in selected_models:
            clients["Claude"] = router
        if "Gemini" in selected_models:
            clients["Gemini"] = router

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

QUESTION = """

# Q4: Shift Hi

When receiving a message through The Oracle, the recipient receives one word at a time. The words are often difficult to interpret until the word "Hi" appears. Once "Hi" is received, the words must be rearranged, starting with the word immediately after "Hi" and continuing to the end of the message. Then, continue from the beginning of the message up to the word before "Hi".

In the year 2199, the sixth-generation Noey receives a message from The Oracle and wants to decode it. Therefore, Noey wants to install a word-rearranging program called Shift Hi into their brain.

## Instructions

Write a program called Shift Hi to decode The Oracle's message by rearranging the words.

### Input

The program receives one word at a time and stops when it encounters the word "Noe". The word "Noe" **must not** be included in the message.

### Output

The program displays the message after rearranging the words.

## Examples

### Case 1

Input

```plaintext
a
beginning
has
an
end
Hi
Everything
that
has
Noe
```

Output

```plaintext
Everything that has a beginning has an end
```

### Case 2

Input

```plaintext
no
spoon
Hi
There
is
Noe
```

Output

```plaintext
There is no spoon
```

### Case 3

Input

```plaintext
Not
all
those
who
wander
are
lost;
The
old
that
is
strong
does
not
wither,
Deep
roots
are
not
reached
by
the
frost.
Hi
All
that
is
gold
does
not
glitter,
Noe
```

Output

```plaintext
All that is gold does not glitter, Not all those who wander are lost; The old that is strong does not wither, Deep roots are not reached by the frost.
```

*Okay, this is not from The Matrix, but it's a shame that you probably don't know this poem.*

### Case 4

Input

```plaintext
Fear,
doubt,
and
disbelief.
Free
your
mind.
Hi
You
have
to
let
it
all
go,
Neo.
Noe
```

Output

```plaintext
You have to let it all go, Neo. Fear, doubt, and disbelief. Free your mind.
```




"""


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
    
    user_message = (
        f"ORIGINAL PROGRAMMING QUESTION (BACKGROUND CONTEXT):\n{QUESTION}\n\n"
        f"STUDENT PSEUDOCODE:\n{pseudocode}\n\n"
        "Convert the student's pseudocode into Python. "
        "Use the question for context, but base the implementation on the pseudocode "
        "rather than independently solving the question."
    )
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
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
    parser = argparse.ArgumentParser(description="Generate code with GPT (OpenAI), Claude and Gemini (OpenRouter), including question context")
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
