
from google import genai

# Gemini API key
client = genai.Client(api_key="")


# Function to generate code
def generate_code(task):
    prompt = f"""
    Generate Python source code for this task:
    {task}

    Write clean code with comments.
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return response.text


# Function to review code
def review_code(code):
    prompt = f"""
    Review the following source code.

    Check for:
    1. Bugs and errors
    2. Code quality
    3. Readability
    4. Performance
    5. Suggestions for improvement

    Source Code:
    {code}
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return response.text


# Main program
print("=== AI Code Generator and Code Reviewer ===")
print("1. Generate Source Code")
print("2. Review Source Code from File")

choice = input("Enter your choice: ")

try:

    if choice == "1":
        task = input("Enter programming task: ")

        result = generate_code(task)

        print("\nGenerated Code:\n")
        print(result)

        filename = "generated_code.txt"


    elif choice == "2":
        filepath = input("Enter source code file path: ")

        # Read source code from file
        with open(filepath, "r", encoding="utf-8") as file:
            code = file.read()

        result = review_code(code)

        print("\nCode Review:\n")
        print(result)

        filename = "code_review.txt"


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
