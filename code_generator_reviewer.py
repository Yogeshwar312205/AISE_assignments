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
                raise RuntimeError(
                    "Gemini did not respond within 180 seconds. Try again later."
                ) from error
            time.sleep(2)
        except URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                if attempt == 2:
                    raise RuntimeError(
                        "Gemini connection timed out. Check your internet connection."
                    ) from error
                time.sleep(2)
            else:
                raise RuntimeError(
                    f"Could not connect to Gemini: {error.reason}"
                ) from error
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


def build_generation_prompt(language: str, request: str) -> str:
    return f"""You are an expert software developer.
Generate complete, runnable {language} source code for this request:

{request}

Return only the source code without Markdown fences or explanations.
Use clear naming, appropriate error handling, and secure coding practices.
"""


def build_review_prompt(language: str, source_code: str) -> str:
    return f"""You are a senior software engineer performing a code review.
Review the following {language} source code.

Provide:
1. A short summary
2. Critical, high, medium, and low severity findings
3. Bugs and correctness issues
4. Security concerns
5. Performance and maintainability concerns
6. Specific fixes with corrected code snippets where useful
7. Tests that should be added

Do not invent problems. If a category has no findings, say so.

Source code:
```{language}
{source_code}
```
"""


def remove_code_fences(source_code: str) -> str:
    lines = source_code.strip().splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip() + "\n"


def read_source(arguments: argparse.Namespace) -> str:
    if arguments.file:
        try:
            return arguments.file.read_text(encoding="utf-8")
        except OSError as error:
            raise RuntimeError(f"Could not read {arguments.file}: {error}") from error
    if arguments.code:
        return arguments.code
    raise RuntimeError("Provide either --file or --code for code review.")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate source code and review code with Gemini."
    )
    subparsers = parser.add_subparsers(dest="operation")

    generate = subparsers.add_parser("generate", help="Generate source code")
    generate.add_argument("--language", required=True, help="Programming language")
    generate.add_argument("--request", required=True, help="Description of the code")
    generate.add_argument("--output", type=Path, help="Save generated code to a file")
    generate.add_argument("--model", default="gemini-3.5-flash-lite")

    review = subparsers.add_parser("review", help="Review source code")
    review.add_argument("--language", required=True, help="Programming language")
    source_group = review.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--file", type=Path, help="Source file to review")
    source_group.add_argument("--code", help="Source code to review")
    review.add_argument("--output", type=Path, help="Save the review to a file")
    review.add_argument("--model", default="gemini-3.5-flash-lite")
    return parser.parse_args()


def interactive() -> argparse.Namespace:
    print("\nGemini Code Generator and Reviewer")
    print("----------------------------------")
    operation = input("Choose an operation (generate/review): ").strip().lower()
    language = input("Programming language: ").strip()
    if operation == "generate":
        return argparse.Namespace(
            operation=operation,
            language=language,
            request=input("What should the code do? ").strip(),
            output=None,
            model="gemini-3.5-flash-lite",
        )
    if operation == "review":
        source = input("Enter the path of the source file to review: ").strip()
        return argparse.Namespace(
            operation=operation,
            language=language,
            file=Path(source),
            code=None,
            output=None,
            model="gemini-3.5-flash-lite",
        )
    raise RuntimeError("Operation must be generate or review.")


def main() -> int:
    arguments = parse_arguments()
    if not arguments.operation:
        arguments = interactive()

    try:
        if arguments.operation == "generate":
            prompt = build_generation_prompt(arguments.language, arguments.request)
            result = remove_code_fences(
                generate_with_gemini(prompt, get_api_key(), arguments.model)
            )
        elif arguments.operation == "review":
            source_code = read_source(arguments)
            prompt = build_review_prompt(arguments.language, source_code)
            result = generate_with_gemini(prompt, get_api_key(), arguments.model)
        else:
            raise RuntimeError("Operation must be generate or review.")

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
