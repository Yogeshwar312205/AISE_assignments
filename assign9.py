import argparse
import getpass
import json
import os
import socket
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


def read_json_response(response: Any) -> dict[str, Any]:
    try:
        return json.loads(response.read().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError("The API returned an invalid JSON response.") from error


def post_json(url: str, body: dict[str, Any]) -> dict[str, Any]:
    for attempt in range(3):
        request = Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=180) as response:
                return read_json_response(response)
        except HTTPError as error:
            try:
                details = read_json_response(error)
                message = details.get("error", {}).get("message", str(error))
            except RuntimeError:
                message = str(error)
            raise RuntimeError(f"API request failed: {message}") from error
        except (TimeoutError, socket.timeout) as error:
            if attempt == 2:
                raise RuntimeError("Gemini did not respond within 180 seconds.") from error
            time.sleep(2)
        except URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                if attempt == 2:
                    raise RuntimeError("Gemini connection timed out.") from error
                time.sleep(2)
            else:
                raise RuntimeError(f"Could not connect to Gemini: {error.reason}") from error
    raise RuntimeError("Gemini request failed.")


def generate_with_gemini(prompt: str, api_key: str, model: str) -> str:
    endpoint = GEMINI_ENDPOINT.format(model=quote(model, safe=""))
    payload = post_json(
        f"{endpoint}?key={quote(api_key, safe='')}",
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2},
        },
    )
    try:
        text = payload["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError("Gemini returned no generated text.") from error
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("Gemini returned no generated text.")
    return text.strip()


def get_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key
    if not sys.stdin.isatty():
        raise RuntimeError("GEMINI_API_KEY is not set.")
    api_key = getpass.getpass("Enter your Gemini API key: ").strip()
    if not api_key:
        raise RuntimeError("A Gemini API key is required.")
    return api_key


def read_source(file_path: Path | None, code: str | None) -> str:
    if file_path:
        try:
            return file_path.read_text(encoding="utf-8")
        except OSError as error:
            raise RuntimeError(f"Could not read {file_path}: {error}") from error
    if code:
        return code
    raise RuntimeError("Provide either --file or --code.")


def build_test_prompt(source_code: str) -> str:
    return f"""You are an expert Python test engineer.
Generate a complete pytest test module for this Python program:

```python
{source_code}
```

Cover normal behavior, edge cases, invalid inputs, exceptions, and important
boundary conditions. Use clear test names and pytest fixtures where useful.
Do not assume behavior that is not supported by the source code.
Return only executable Python test code without Markdown fences or explanations.
"""


def build_bug_prompt(source_code: str) -> str:
    return f"""You are a senior Python developer performing a bug analysis.
Analyze this Python program:

```python
{source_code}
```

Report only evidence-based findings. For each finding include severity
(critical, high, medium, or low), location or function, explanation, impact,
and a specific fix. Check correctness, exceptions, input validation, security,
resource handling, and performance. Also list assumptions and recommend tests.
If no bugs are found, say so clearly.
"""


def remove_code_fences(text: str) -> str:
    lines = text.strip().splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip() + "\n"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate pytest tests and detect Python bugs with Gemini."
    )
    subparsers = parser.add_subparsers(dest="operation")

    tests = subparsers.add_parser("tests", help="Generate pytest unit tests")
    tests.add_argument("--file", type=Path, help="Python source file")
    tests.add_argument("--code", help="Python source code")
    tests.add_argument("--output", type=Path, help="Save tests to a file")
    tests.add_argument("--model", default="gemini-3.5-flash-lite")

    bugs = subparsers.add_parser("bugs", help="Detect bugs in Python code")
    bugs.add_argument("--file", type=Path, help="Python source file")
    bugs.add_argument("--code", help="Python source code")
    bugs.add_argument("--output", type=Path, help="Save the analysis to a file")
    bugs.add_argument("--model", default="gemini-3.5-flash-lite")

    return parser.parse_args()


def interactive() -> argparse.Namespace:
    print("\nGemini Python Test Generator and Bug Detector")
    print("---------------------------------------------")
    operation = input("Choose an operation (tests/bugs): ").strip().lower()
    source_path = Path(input("Enter the Python file path: ").strip())
    return argparse.Namespace(
        operation=operation,
        file=source_path,
        code=None,
        output=None,
        model="gemini-3.5-flash-lite",
    )


def main() -> int:
    arguments = parse_arguments()
    if not arguments.operation:
        arguments = interactive()

    try:
        source_code = read_source(arguments.file, arguments.code)
        if arguments.operation == "tests":
            result = remove_code_fences(
                generate_with_gemini(
                    build_test_prompt(source_code),
                    get_api_key(),
                    arguments.model,
                )
            )
        elif arguments.operation == "bugs":
            result = generate_with_gemini(
                build_bug_prompt(source_code),
                get_api_key(),
                arguments.model,
            )
        else:
            raise RuntimeError("Operation must be tests or bugs.")

        if arguments.output:
            arguments.output.write_text(result, encoding="utf-8")
            print(f"Result saved to {arguments.output}")
        else:
            print("\n" + result)
    except (OSError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
