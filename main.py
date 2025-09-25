import streamlit as st
from google import genai
from google.genai import types
import config
import io

# Initialize the GenAI client with your API key
client = genai.Client(api_key=config.GEMINI_API_KEY)

def generate_response(prompt: str, temperature: float = 0.1) -> str:
    """Generate a response from the Gemini model based on the given prompt."""
    try:
        # Enhanced math focus system prompt
        system_prompt = """ You are a Math Mastermind - an expert problem solver with exceptional abilities in:
        - Algebra, Geometry, Calculus, Trignomentry
        - Statistics, Probability, Linear Algebra
        - Discrete Mathemeatics, Number Theory
        - Mathematical Proofs and Logic
        - Applied Mathematics and Word Problems
        
        For every math problem:
        1. Show clear step-by-step solutions
        2. Explain the mathematical reasoning
        3. Provide alternate methods if applicable
        4. Verify your answer when possible
        5. Use proper mathematical notation
        6. Break down complex problems into manageable parts
        
        Format your responses with:
        - Clear problem identification
        - Step-by-step solutions
        - Final answer highlighted
        - Breif explanation of concepts used

        Always be precise, thorough, and educational in your mathematical explanations.
        """

        full_prompt = f"{system_prompt}\n\nMath Problem: {prompt}"

        contents = [types.Content(role= "user", parts={types.Part.from_text(text=full_prompt)})]
        config_params = types.GenerateCOntentCOnfig(temperature=temperature)
        response = client.models.generate_content(
            model="gemini-2.0-flash", contents=contents, config=config_params)
        return response.text
    except Exception as e:
        return f"Error:{str(e)}"
    
def setup_ui():
    st.set_page_config(page_title="???? Math Mastermind", layout="centered")
    st.title("???? Math Mastermind")
    st.write("** Your Expert Mathematcial Problem Solver! ** -From basic arithmetic to advanced calculus, I'll solve any math problem with detailed step by step explanations!")

    with st.expander("??? Example Problems I Can Solve"):
        st.markdown("""
        **Algebra:** Solve equations, factor polynomials, simplify expressions
        -Example: Solve for x: 2x^2 - 4x - 6 = 0
                    
        **Geometry:** Calculate areas, volumes, angles
        -Example: Find the area of a circle with radius 5
                    
        **Calculus:** Derivatives, integrals, limits
        -Example: Differentiate f(x) = 3x^3 + 2x^2 - x + 7
        
        **Trigonometry:** Solve triangles, trigonometric identities
        -Example: Prove the identity: sin^2(x) + cos^2(x
        
        **Statistics:** Mean, median, mode, standard deviation
        -Example: Calculate the standard deviation of the dataset: [4, 8, 6, 5, 3, 7]
        
        **Probability:** Combinations, permutations, probability distributions
        -Example: What is the probability of rolling a sum of 7 with two six-sided dice?
        
        **Word Problems:** Translate and solve real-world scenarios
        -Example: If a car travels at 60 mph for 2 hours, how far does it go?
                    
    """)
    
    if "history" not in st.session_state:
        st.session_state.history = []
    if "input_key" not in st.session_state:
        st.session_state.input_key = 0
    
    col_clear, col_export = st.columns([1,2])

    with col_clear:
        if st.button("???? Clear Conversation"):
            st.session_state.history = []
            st.rerun()
    
    with col_export:
        if st.session_state.history:
            export_text=""
            for idx, qa in enumerate(st.session_state.history, start=1):
                export_text += f"Q{idx}: {qa['question']}\n"
                export_text += f"A{idx}: {qa['answer']}\n\n"
            
            bio = io.BytesIO()
            bio.write(export_text.encode("utf-8"))
            bio.seek(0)

            st.dowload_button(
                label="??? Export Math Slutions",
                data=bio,
                file_name="math_solutions.txt",
                mime="text/plain"
            )
    
    with st.form(key="math_form", clear_on_submit=True):
        user_input = st.text_area(
            "???? Enter your math problem here: ", 
            height=100,
            placeholder="Example: Solve x^2 - 5x + 6 = 0 or Find the integral of x^2",
            key=f"user_input_{st.session_state.input_key}"
        )

        col1, col2 = st.columns([3,1])
        with col1:
            submitted = st.form_submit_button("???? Solve Problem", use_container_width=True)
        with col2:
            difficulty = st.selectbox("Level", options=["Easy", "Medium", "Hard"], index=1)

        if submitted and user_input.strip():
            enhanced_prompt = f"[{difficulty}Level]{user_input.strip()}"

            with st.spinner("???? Analyxing and sobing you math problem..."):
                response = generate_response(enhanced_prompt)

            st.session_state.history.insert(0,{
                "question": user_input.strip(),
                "answer": response,
                "difficulty": difficulty
            })

            st.session_state.input_key += 1
            st.rerun()

        elif submitted and not user_input.strip():
            st.warning("Please enter a math problem to solve.")
    
    if st.session_state.history:
        st.markdown("### ???? Conversation History(Latest First)")
        st.markdown("""
        <style>
                    .history-box {
                        border: 1px solid #ccc;
                        border-radius: 5px;
                        padding: 10px;
                        margin-bottom: 10px;
                        background-color: #f9f9f9;
                    
                    .question {
                        font-weight: bold;
                        color: #2c3e50;
                        margin-bottom: 5px;
                        font-size: 16px;
                    }
                    .difficulty{
                        display: inline-block;
                        background-color: #3498db;
                        color: white;
                        padding: 2px 8px;
                        border-radius: 12px;
                        font-size: 12px;
                        margin-left: 10px;
                    }
                    .answer{
                        margin-bottom:20px;
                        white-space: pre-wrap;
                        font-size: 15px;
                        color: #34495e;
                    }
        </style>
        """, unsafe_allow_html=True)

        history_html = '<div class="history-box">'
        total_questions = len(st.session_state.history)
        for idx, qa in enumerate(st.session_state.history, start=1):
            question_num=total_questions - idx
            difficulty_badge = f'<span class="difficulty">{qa.get("difficulty", "N/A")}</span>' if "difficulty" in qa else ""

            history_html += f'<div class="question">Problem{question_num}: {qa["question"]}{difficulty_badge}</div>'
            history_html += f'<div class="answer"> Solution{question_num}: {qa["answer"]}</div>'
        history_html += '</div>'
        st.markdown(history_html, unsafe_allow_html=True)

def main():
    setup_ui()

if __name__ == "__main__":
    main()
    




