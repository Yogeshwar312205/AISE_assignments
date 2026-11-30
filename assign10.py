import ast
import json
import os
import socket
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import streamlit as st


GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)

WORKFLOWS = {
    "Requirement Analyzer": (
        "Analyze the requirements and produce a structured SRS-style report "
        "with an overview, actors, functional requirements, non-functional "
        "requirements, use cases, data requirements, constraints, assumptions, "
        "risks, and questions needing clarification."
    ),
    "Code Generator": (
        "Generate complete, runnable source code for the requested feature. "
        "Include appropriate validation, error handling, secure defaults, and "
        "a short usage section after the code."
    ),
    "Documentation Generator": (
        "Create professional software documentation with an overview, "
        "installation, configuration, usage, API or module details, examples, "
        "and troubleshooting guidance."
    ),
    "Test Case Generator": (
        "Generate a detailed test plan containing test case IDs, preconditions, "
        "steps, test data, expected results, priority, positive cases, negative "
        "cases, boundary cases, and integration considerations."
    ),
}


def is_code_workflow(workflow: str) -> bool:
    return workflow == "Code Generator"


def read_json_response(response: Any) -> dict[str, Any]:
    try:
        return json.loads(response.read().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError("Gemini returned an invalid JSON response.") from error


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
            raise RuntimeError(f"Gemini API request failed: {message}") from error
        except (TimeoutError, socket.timeout) as error:
            if attempt == 2:
                raise RuntimeError("Gemini did not respond within 180 seconds.") from error
            time.sleep(2)
        except URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                if attempt == 2:
                    raise RuntimeError("The connection to Gemini timed out.") from error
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
        raise RuntimeError("Gemini returned no generated content.") from error
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("Gemini returned no generated content.")
    return text.strip()


def build_prompt(
    workflow: str,
    project_name: str,
    requirements: str,
    language: str = "Python",
) -> str:
    language_instruction = (
        f"Generate the code in {language}."
        if is_code_workflow(workflow)
        else ""
    )   
    output_instruction = (
        "Return only the complete source code without Markdown fences or explanations."
        if is_code_workflow(workflow)
        else "Use clear Markdown headings and tables where appropriate."
    )
    return f"""You are an expert software engineer and analyst.
Perform the following task: {WORKFLOWS[workflow]}
{language_instruction}

Project name: {project_name}
Project requirements or context:
{requirements}

{output_instruction} Be precise and evidence-based. Clearly label assumptions
instead of inventing facts.
"""


def get_api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


def remove_code_fences(text: str) -> str:
    lines = text.strip().splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def check_python_syntax(source_code: str) -> tuple[bool, str]:
    try:
        ast.parse(source_code)
    except SyntaxError as error:
        location = f"line {error.lineno}, column {error.offset}"
        return False, f"{error.msg} ({location})"
    return True, "Python syntax is valid."


def render_result(
    result: str,
    workflow: str,
    language: str,
    syntax_check: tuple[bool, str] | None,
) -> None:
    st.subheader("Generated Result")
    if is_code_workflow(workflow):
        st.code(result)
        if language == "Python" and syntax_check:
            is_valid, message = syntax_check
            if is_valid:
                st.success(message)
            else:
                st.error(f"Python syntax error: {message}")
        file_name = "generated_code.py" if language == "Python" else "generated_code.txt"
        mime_type = "text/plain"
    else:
        st.markdown(result)
        file_name = f"{workflow.lower().replace(' ', '_')}.md"
        mime_type = "text/markdown"
    st.download_button(
        "Download result",
        data=result,
        file_name=file_name,
        mime=mime_type,
    )


def main() -> None:
    st.set_page_config(
        page_title="AI Software Engineering Tool",
        page_icon="🛠️",
        layout="wide",
    )
    st.title("AI-Assisted Software Engineering Tool")
    st.caption("Generate requirements, code, documentation, or test cases with Gemini.")

    with st.sidebar:
        st.header("Configuration")
        workflow = st.selectbox("Choose a workflow", list(WORKFLOWS))
        model = st.text_input("Gemini model", value="gemini-3.5-flash-lite")
        api_key = get_api_key()
        if api_key:
            st.success("GEMINI_API_KEY loaded from environment.")
        else:
            api_key = st.text_input("Gemini API key", type="password")
            st.info("For safety, prefer setting GEMINI_API_KEY in your terminal.")

    previous_workflow = st.session_state.get("selected_workflow")
    if previous_workflow and previous_workflow != workflow:
        st.session_state.pop("result", None)
        st.session_state.pop("syntax_check", None)
    st.session_state["selected_workflow"] = workflow

    project_name = st.text_input(
        "Project name",
        placeholder="Example: Campus Management System",
    )
    input_label = (
        "Describe the code you want to generate"
        if is_code_workflow(workflow)
        else "Requirements or project context"
    )
    input_placeholder = (
        "Example: Create a calculator with add, subtract, multiply, and divide functions."
        if is_code_workflow(workflow)
        else (
            "Describe the system, users, features, technology preferences, "
            "and constraints in detail."
        )
    )
    requirements = st.text_area(
        input_label,
        height=280,
        placeholder=input_placeholder,
    )
    language = "Python"
    if is_code_workflow(workflow):
        language = st.selectbox(
            "Programming language",
            ("Python", "JavaScript", "Java", "C++", "C#"),
        )

    if st.button("Generate", type="primary", use_container_width=True):
        if not api_key:
            st.error("Enter a Gemini API key or set GEMINI_API_KEY.")
        elif not project_name.strip():
            st.error("Enter a project name.")
        elif not requirements.strip():
            st.error("Enter project requirements or context.")
        else:
            prompt = build_prompt(
                workflow,
                project_name.strip(),
                requirements.strip(),
                language,
            )
            with st.spinner("Gemini is generating your result..."):
                try:
                    result = generate_with_gemini(prompt, api_key, model.strip())
                except RuntimeError as error:
                    st.error(str(error))
                else:
                    if is_code_workflow(workflow):
                        result = remove_code_fences(result)
                        if language == "Python":
                            st.session_state["syntax_check"] = check_python_syntax(result)
                    st.session_state["result"] = result
                    st.session_state["workflow"] = workflow
                    st.session_state["language"] = language

    if st.session_state.get("result"):
        render_result(
            st.session_state["result"],
            st.session_state.get("workflow", workflow),
            st.session_state.get("language", language),
            st.session_state.get("syntax_check"),
        )


if __name__ == "__main__":
    main()
