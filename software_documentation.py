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


DOCUMENT_TYPES = {
    "srs": "a complete Software Requirements Specification (SRS)",
    "stories": "a set of well-written Agile user stories",
    "documentation": "clear technical software documentation",
}

GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


def build_prompt(document_type: str, project_name: str, description: str) -> str:
    requested_document = DOCUMENT_TYPES[document_type]
    return f"""You are a senior software analyst and technical writer.
Generate {requested_document} for the following project.

Project name: {project_name}
Project description:
{description}

Use Markdown headings and lists. Make reasonable assumptions, but label them
clearly. Do not invent external facts, credentials, or implementation results.
"""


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
                    "Gemini did not respond within 180 seconds. "
                    "Check your internet connection and try again."
                ) from error
            time.sleep(2)
        except URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                if attempt == 2:
                    raise RuntimeError(
                        "Gemini connection timed out. Check your internet connection "
                        "and try again."
                    ) from error
                time.sleep(2)
            else:
                raise RuntimeError(
                    f"Could not connect to the API: {error.reason}"
                ) from error


def generate_with_gemini(prompt: str, api_key: str, model: str) -> str:
    models = [model]
    for fallback in ("gemini-3.5-flash-lite", "gemini-2.5-flash"):
        if fallback not in models:
            models.append(fallback)

    last_error = None
    for current_model in models:
        endpoint = GEMINI_ENDPOINT.format(model=quote(current_model, safe=""))
        try:
            payload = post_json(
                f"{endpoint}?key={quote(api_key, safe='')}",
                {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 0.3},
                },
            )
            try:
                text = payload["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError, TypeError) as error:
                raise RuntimeError("Gemini returned no generated text.") from error
            if not isinstance(text, str) or not text.strip():
                raise RuntimeError("Gemini returned no generated text.")
            return text.strip()
        except RuntimeError as error:
            last_error = error
            if "high demand" not in str(error).lower():
                raise
            time.sleep(2)

    raise RuntimeError(
        "All Gemini models are currently experiencing high demand. "
        "Please try again later."
    ) from last_error


def get_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key
    if not sys.stdin.isatty():
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Set it before running in non-interactive mode."
        )
    api_key = getpass.getpass("Enter your Gemini API key: ").strip()
    if not api_key:
        raise RuntimeError("A Gemini API key is required.")
    return api_key


def generate_document(
    document_type: str,
    project_name: str,
    description: str,
    model: str | None = None,
) -> str:
    prompt = build_prompt(document_type, project_name, description)
    return generate_with_gemini(
        prompt,
        get_api_key(),
        model or "gemini-3.5-flash-lite",
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate SRS, user stories, or software documentation with Gemini."
    )
    parser.add_argument("--type", dest="document_type", choices=DOCUMENT_TYPES)
    parser.add_argument("--project", help="Project name")
    parser.add_argument("--description", help="Short project description")
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--output", type=Path, help="Save the result to a Markdown file")
    return parser.parse_args()


def choose_option(prompt: str, options: tuple[str, ...]) -> str:
    while True:
        value = input(f"{prompt} ({'/'.join(options)}): ").strip().lower()
        if value in options:
            return value
        print(f"Please choose one of: {', '.join(options)}")


def run_interactive() -> argparse.Namespace:
    print("\nGemini Software Documentation Generator")
    print("----------------------------------------")
    return argparse.Namespace(
        document_type=choose_option("Document type", tuple(DOCUMENT_TYPES)),
        project=input("Project name: ").strip(),
        description=input("Project description: ").strip(),
        model="gemini-3.5-flash-lite",
        output=None,
    )


def main() -> int:
    arguments = parse_arguments()
    if not any(
        (
            arguments.document_type,
            arguments.project,
            arguments.description,
        )
    ):
        arguments = run_interactive()

    missing = [
        name
        for name, value in (
            ("--type", arguments.document_type),
            ("--project", arguments.project),
            ("--description", arguments.description),
        )
        if not value
    ]
    if missing:
        print(f"Missing required arguments: {', '.join(missing)}", file=sys.stderr)
        return 2

    try:
        result = generate_document(
            arguments.document_type,
            arguments.project,
            arguments.description,
            arguments.model,
        )
        if arguments.output:
            arguments.output.write_text(result + "\n", encoding="utf-8")
            print(f"Document saved to {arguments.output}")
        else:
            print("\n" + result)
    except (OSError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
