
from google import genai

# Gemini API key
client = genai.Client(api_key="")


# Function to generate unit test cases
def generate_tests(code):
    prompt = f"""
    Generate Python unit test cases for the following code.

    Requirements:
    1. Use unittest framework.
    2. Test normal cases.
    3. Test edge cases.
    4. Test invalid inputs if applicable.
    5. Provide complete executable test code.

    Source Code:
    {code}
    """

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text


# Function to detect bugs
def detect_bugs(code):
    prompt = f"""
    Analyze the following Python code and detect bugs.

    Check for:
    1. Syntax errors
    2. Logical errors
    3. Runtime errors
    4. Edge cases
    5. Suggested corrections

    Source Code:
    {code}

    Provide the bug report in a structured format.
    """

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text


# Main program
print("=== AI Unit Test Generator and Bug Detector ===")
print("1. Generate Unit Test Cases")
print("2. Detect Bugs")

choice = input("Enter your choice: ")

try:

    if choice == "1":
        filepath = input("Enter Python file path: ")

        # Read source code
        with open(filepath, "r", encoding="utf-8") as file:
            code = file.read()

        result = generate_tests(code)

        print("\n=== Generated Unit Test Cases ===")
        print(result)

        filename = "test_cases.txt"

    elif choice == "2":
        filepath = input("Enter Python file path: ")

        # Read source code
        with open(filepath, "r", encoding="utf-8") as file:
            code = file.read()

        result = detect_bugs(code)

        print("\n=== Bug Detection Report ===")
        print(result)

        filename = "bug_report.txt"

    else:
        print("Invalid choice!")
        exit()

    # Save result
    with open(filename, "w", encoding="utf-8") as file:
        file.write(result)

    print("\nResult saved to", filename)

except FileNotFoundError:
    print("Error: File not found!")

except Exception as e:
    print("Error:", e)
