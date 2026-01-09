import streamlit as st
import PyPDF2
import random

# =========================
# QUESTION BANK
# =========================
question_bank = {
    "Software Engineer": {
        "technical": [
            "Explain how a hash map works internally.",
            "Write a function to reverse a linked list.",
            "What is the time complexity of quicksort?"
        ],
        "hypothetical": [
            "If your project is delayed due to a teammate, how would you handle it?",
            "Suppose the server crashes during peak hours, what steps would you take?"
        ],
        "iq": [
            "If you have 3 boxes, one with apples, one with oranges, and one mixed, how do you pick one fruit and know all boxes correctly?",
            "What comes next in the series: 2, 6, 12, 20, ?"
        ]
    },
    "Data Scientist": {
        "technical": [
            "Explain the difference between supervised and unsupervised learning.",
            "What is overfitting and how do you prevent it?"
        ],
        "hypothetical": [
            "If your model gives biased results, what steps would you take?",
            "Suppose your client wants high accuracy but you have limited data, how do you handle it?"
        ],
        "iq": [
            "You have a die with numbers 1-6. What is the probability of rolling a sum of 7 with two dice?",
            "If 5 machines take 5 minutes to make 5 products, how long do 100 machines take to make 100 products?"
        ]
    }
}

# =========================
# RESUME PARSING
# =========================
def parse_resume(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return {
        "skills": extract_skills(text),
        "education": extract_education(text),
        "projects": extract_projects(text)
    }

def extract_skills(text):
    keywords = ["Python", "Java", "React", "ML", "SQL", "AI", "DSA"]
    return [k for k in keywords if k.lower() in text.lower()]

def extract_education(text):
    edu_keywords = ["B.Tech", "M.Tech", "BSc", "MSc"]
    return [k for k in edu_keywords if k.lower() in text.lower()]

def extract_projects(text):
    lines = text.split("\n")
    projects = [l for l in lines if "project" in l.lower()]
    return projects[:5]

# =========================
# SCORING LOGIC
# =========================
def score_answer(answer, category):
    score = {"technical": 0, "communication":0, "problem_solving":0, "overall":0}
    
    length = len(answer.strip())
    clarity = min(length / 80, 1)  # Long enough → clear
    confidence = 1 if "I think" not in answer else 0.5
    
    if category == "technical":
        score["technical"] = clarity * confidence
        score["problem_solving"] = 0.5 * confidence
    elif category == "hypothetical":
        score["problem_solving"] = clarity * confidence
        score["communication"] = 0.7 * clarity
    elif category == "iq":
        score["problem_solving"] = clarity * confidence
        score["communication"] = 0.3 * clarity
    
    score["overall"] = round((score["technical"] + score["communication"] + score["problem_solving"])/3, 2)
    return score

# =========================
# INTERVIEW ENGINE
# =========================
class Interviewer:
    def __init__(self, profile, role, difficulty="adaptive"):
        self.profile = profile
        self.role = role
        self.difficulty = difficulty
        self.question_count = 0

    def next_question(self, last_answer=None):
        self.question_count += 1

        # Follow-up logic for short answers
        if last_answer:
            if len(last_answer.strip()) < 30:
                return {"question": "Your previous answer was vague. Can you explain in detail?", "category": "followup"}
        
        # Randomly select a question category
        categories = ["technical", "hypothetical", "iq"]
        category = random.choice(categories)
        question = random.choice(question_bank[self.role][category])
        return {"question": question, "category": category}

# =========================
# STREAMLIT APP
# =========================

# --- Initialize session state keys safely ---
if 'interviewer' not in st.session_state:
    st.session_state['interviewer'] = None
if 'last_answer' not in st.session_state:
    st.session_state['last_answer'] = None
if 'score_list' not in st.session_state:
    st.session_state['score_list'] = []
if 'interview_complete' not in st.session_state:
    st.session_state['interview_complete'] = False

st.set_page_config(page_title="AI Interviewer", layout="centered")
st.title("💼 Professional AI Interviewer")

# --- Upload Resume ---
st.subheader("Step 1: Upload Resume (PDF)")
uploaded_file = st.file_uploader("Upload PDF", type="pdf")

if uploaded_file:
    profile_data = parse_resume(uploaded_file)
    st.write("Parsed Resume Data:", profile_data)

    # --- Setup Interview ---
    st.subheader("Step 2: Setup Interview")
    role = st.selectbox("Select Job Role", ["Software Engineer", "Data Scientist"])
    difficulty = st.selectbox("Select Difficulty", ["Easy", "Medium", "Hard", "Adaptive"])

    if st.button("Start Interview"):
        st.session_state['interviewer'] = Interviewer(profile_data, role, difficulty)
        st.session_state['last_answer'] = None
        st.session_state['score_list'] = []
        st.session_state['interview_complete'] = False
        st.experimental_rerun()

# --- Interview Flow ---
if st.session_state['interviewer'] is not None and not st.session_state['interview_complete']:
    interviewer = st.session_state['interviewer']
    last_answer = st.session_state['last_answer']
    question_data = interviewer.next_question(last_answer)

    st.subheader(f"Question {interviewer.question_count}")
    st.write(question_data["question"])
    st.write(f"⏱️ Time Limit: 90 seconds")

    answer = st.text_area("Your Answer Here")
    if st.button("Submit Answer"):
        if answer.strip() == "":
            st.warning("Please type an answer!")
        else:
            score = score_answer(answer, question_data["category"])
            st.session_state['score_list'].append({"question": question_data["question"], "score": score})
            st.session_state['last_answer'] = answer

            # Limit to 10 questions
            if interviewer.question_count >= 10:
                st.session_state['interview_complete'] = True

            # Safe rerun
            st.experimental_rerun()

# --- Final Report ---
if st.session_state['interview_complete']:
    st.subheader("📄 Interview Report")
    scores = st.session_state['score_list']
    total_overall = 0
    for idx, q in enumerate(scores):
        st.write(f"**Q{idx+1}:** {q['question']}")
        st.write(f"Score: {q['score']}")
        total_overall += q['score']['overall']
    
    average_score = round(total_overall / len(scores), 2)
    st.write(f"**Overall Interview Score:** {average_score}/1.0")

    st.success("✅ Interview Completed")
