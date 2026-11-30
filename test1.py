
import os
from dotenv import load_dotenv
from google import genai

# Load .env file from the script's directory
from pathlib import Path

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
# Enter your Gemini API key
api_key = os.getenv("API_KEY")

if not api_key:
    raise ValueError("API_KEY not found!")

client = genai.Client(api_key=api_key)


def generate_document(project_idea, doc_type):
    prompt = f"""
    You are a Software Engineering expert.

    Project Idea: {project_idea}

    Generate {doc_type} for this software project.

    If SRS, include:
    - Introduction
    - Purpose
    - Scope
    - Functional Requirements
    - Non-Functional Requirements
    - User Requirements

    If User Stories, generate stories in the format:
    As a user, I want to [feature], so that [benefit].

    If Documentation, include:
    - Project Overview
    - Features
    - Technologies Used
    - Installation
    - Usage

    Make the output clear and structured.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


# Main application
print("=== AI Software Documentation Generator ===")

project_idea = input("Enter your project idea: ")

print("\nChoose document type:")
print("1. SRS")
print("2. User Stories")
print("3. Software Documentation")

choice = input("Enter choice (1-3): ")

if choice == "1":
    doc_type = "Software Requirement Specification (SRS)"
elif choice == "2":
    doc_type = "User Stories"
elif choice == "3":
    doc_type = "Software Documentation"
else:
    print("Invalid choice!")
    exit()

try:
    result = generate_document(project_idea, doc_type)

    print("\n=== Generated Output ===\n")

    print(result)

    # Save output to a text file
    with open("generated_document.txt", "w", encoding="utf-8") as file:
        file.write(result)

    print("\nDocument saved to generated_document.txt")

except Exception as e:
    print("Error:", e)
