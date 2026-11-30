
import streamlit as st
from openai import OpenAI
from google import genai

st.title("AI Documentation Generator")

# Select AI provider
provider = st.selectbox("AI Provider", ["OpenAI", "Gemini"])

api_key = st.text_input("API Key", type="password")

# Project details
name = st.text_input("Project Name")
desc = st.text_area("Project Description")

doc = st.selectbox("Document Type",
                   ["SRS", "User Stories", "Software Documentation"])

# Generate document
if st.button("Generate"):

    if not api_key or not name or not desc:
        st.error("Fill all fields")

    else:
        prompt = f"""
        Generate {doc} for project {name}.
        Project Description: {desc}

        Include functional requirements,
        non-functional requirements,
        project scope and user requirements.
        """

        try:
            if provider == "OpenAI":
                client = OpenAI(api_key=api_key)
                response = client.responses.create(
                    model="gpt-5.5", input=prompt
                )
                result = response.output_text

            else:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )
                result = response.text

            st.success("Document Generated!")
            st.markdown(result)

            st.download_button(
                "Download Document",
                result,
                file_name="document.txt"
            )

        except Exception as e:
            st.error(str(e))
