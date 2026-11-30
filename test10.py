
from google import genai

# Enter your Gemini API key
client = genai.Client(api_key="YOUR_GEMINI_API_KEY")


# AI response function
def ask_ai(prompt):
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )
    return response.text


# SRS Generator
def generate_srs(idea):
    prompt = f"""
    Generate a Software Requirement Specification (SRS)
    for the following project:

    {idea}

    Include:
    1. Introduction
    2. Purpose
    3. Scope
    4. Functional Requirements
    5. Non-Functional Requirements
    6. User Requirements
    """
    return ask_ai(prompt)


# Code Generator
def generate_code(task):
    prompt = f"""
    Generate Python source code for this task:

    {task}

    Write clean code with comments.
    """
    return ask_ai(prompt)


# Code Reviewer
def review_code(code):
    prompt = f"""
    Review the following Python source code.

    Check:
    1. Bugs
    2. Readability
    3. Code quality
    4. Performance
    5. Improvements

    Source Code:
    {code}
    """
    return ask_ai(prompt)


# Unit Test Generator and Bug Detector
def test_and_detect(code, option):
    if option == "1":
        prompt = f"""
        Generate executable Python unittest test cases
        for the following code.

        Include normal cases, edge cases and invalid inputs.

        Code:
        {code}
        """
    else:
        prompt = f"""
        Detect syntax, logical and runtime bugs
        in the following Python code.

        Explain the bugs and suggest corrections.

        Code:
        {code}
        """

    return ask_ai(prompt)


# File reading function
def read_file():
    filepath = input("Enter Python file path: ")

    with open(filepath, "r", encoding="utf-8") as file:
        return file.read()


# Main program
print("=== AI-Assisted Software Engineering Tool ===")

print("1. Generate SRS")
print("2. Generate Source Code")
print("3. Review Source Code")
print("4. Generate Unit Test Cases")
print("5. Detect Bugs")

choice = input("Enter your choice: ")

try:

    if choice == "1":
        idea = input("Enter project idea: ")

        print("Generating SRS... Please wait.")
        result = generate_srs(idea)

        filename = "srs.txt"

    elif choice == "2":
        task = input("Enter programming task: ")

        print("Generating code... Please wait.")
        result = generate_code(task)

        filename = "generated_code.txt"

    elif choice == "3":
        code = read_file()

        print("Reviewing code... Please wait.")
        result = review_code(code)

        filename = "code_review.txt"

    elif choice == "4":
        code = read_file()

        print("Generating test cases... Please wait.")
        result = test_and_detect(code, "1")

        filename = "test_cases.txt"

    elif choice == "5":
        code = read_file()

        print("Detecting bugs... Please wait.")
        result = test_and_detect(code, "2")

        filename = "bug_report.txt"

    else:
        print("Invalid choice!")
        exit()

    # Display result
    print("\n=== AI Generated Result ===\n")
    print(result)

    # Save result
    with open(filename, "w", encoding="utf-8") as file:
        file.write(result)

    print("\nResult saved to", filename)

except FileNotFoundError:
    print("Error: File not found!")

except Exception as e:
    print("Error:", e)
