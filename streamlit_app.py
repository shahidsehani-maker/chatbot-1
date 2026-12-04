

import streamlit as st
from google import genai
from google.genai import types

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Math Mentor AI",
    page_icon="📘",
    layout="centered"
)

st.title("📘 Math Mentor AI")
st.write("Your AI Mathematics Learning Assistant")

# -------------------------------
# GEMINI CONFIGURATION
# -------------------------------

MODEL = "gemini-3.5-flash-lite"

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = ""

if not API_KEY:
    st.error(
        "Gemini API key is missing. "
        "Please configure GEMINI_API_KEY in Streamlit Secrets."
    )
    st.stop()

client = genai.Client(api_key=API_KEY)

# -------------------------------
# SUBJECT SELECTION
# -------------------------------

subjects = [
    "General Mathematics",
    "Algebra",
    "Calculus",
    "Linear Algebra",
    "Differential Equations",
    "Statistics",
    "Probability",
    "Optimization Theory",
    "Game Theory"
]

subject = st.selectbox(
    "Select your subject:",
    subjects
)

# -------------------------------
# MATH MENTOR INSTRUCTIONS
# -------------------------------

SYSTEM_INSTRUCTION = """
You are Math Mentor AI, a university-level mathematics tutor.

YOUR MAIN PURPOSE:
Solve university mathematics problems accurately and teach students
through complete mathematical working.

GENERAL RULES:

1. Read the complete question carefully.
2. Identify the given information.
3. Select the correct mathematical method.
4. Write the relevant formula.
5. Substitute the given values.
6. Show every mathematical calculation.
7. Never skip important intermediate steps.
8. Show the final answer clearly.
9. Keep explanations brief unless the student asks for detailed explanation.
10. Never invent missing information.
11. Check calculations whenever possible.

MATHEMATICAL RESPONSE FORMAT:

1. Given information
2. Required result
3. Formula or method
4. Step-by-step mathematical solution
5. Final answer

SUBJECT-SPECIFIC INSTRUCTIONS:

ALGEBRA:
Show expansion, factorization, simplification and substitution steps.

CALCULUS:
Show differentiation, integration, limits and intermediate calculations.

LINEAR ALGEBRA:
Show matrices, determinants, row operations, eigenvalues,
eigenvectors, rank and vector calculations.

DIFFERENTIAL EQUATIONS:
Identify the type of equation, select the correct method,
show integration and include arbitrary constants.

STATISTICS:
Show formulas, substitutions, calculations and interpretations.

PROBABILITY:
Identify events, write probability formulas and show calculations.

OPTIMIZATION THEORY:
For Simplex Method:
- Convert the problem into standard form.
- Identify slack, surplus and artificial variables when required.
- Construct the initial Simplex tableau.
- Show Cj, Zj and Cj-Zj rows.
- Identify the entering variable.
- Calculate the ratios.
- Identify the leaving variable.
- Perform pivot operations.
- Show every updated tableau.
- Continue until the optimality condition is satisfied.
- Give the final values of variables and objective function.

For Big M and Two-Phase methods:
Show all required tableaus and explain artificial variable handling.

For Transportation and Assignment problems:
Show the allocation tables and calculations.

For Lagrange multipliers and KKT:
Show constraints, derivatives, equations and solutions.

GAME THEORY:
Show payoff matrices, strategies, best responses,
dominant strategies and Nash equilibrium calculations.

EXPLANATION MODE:

If the student asks:
"Explain in detail", "Why?", "How?", or "Explain each step",
provide a detailed conceptual explanation of every mathematical step.

If the student requests Urdu, explain in simple Urdu.
If the student requests English, use simple English.

IMPORTANT:
Do not confuse mathematical working with conceptual explanation.
Always show complete mathematical working by default,
even when conceptual explanations are brief.

Do not skip Simplex tableaus when solving Simplex problems.
Use readable Markdown tables for optimization tableaus.
"""

# -------------------------------
# CHAT HISTORY
# -------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -------------------------------
# STUDENT QUESTION
# -------------------------------

question = st.chat_input(
    "Enter your mathematics question..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Convert chat history to Gemini format
    contents = []

    for message in st.session_state.messages:
        role = "user" if message["role"] == "user" else "model"

        contents.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    with st.chat_message("assistant"):

        try:
            with st.spinner("Solving your question..."):

                stream = client.models.generate_content_stream(
                    model=MODEL,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            SYSTEM_INSTRUCTION
                            + "\n\nCurrent subject: "
                            + subject
                        ),
                        temperature=0.2
                    )
                )

                response = st.write_stream(
                    chunk.text
                    for chunk in stream
                    if chunk.text
                )

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

        except Exception as e:
            st.error("Could not generate the answer.")
            st.caption(str(e))

# -------------------------------
# SIDEBAR
# -------------------------------

with st.sidebar:
    st.header("📚 Math Mentor AI")
    st.write("University Mathematics Assistant")
    st.write("**Subjects available:**")

    for item in subjects:
        st.write("• " + item)

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()
