import streamlit as st
import sqlite3
import pandas as pd
import pickle

# -------- PAGE CONFIG --------
st.set_page_config(page_title="Loan AI App", layout="wide")

# -------- LIGHT PROFESSIONAL UI --------
st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(135deg, #f5f7fa, #c3cfe2);
}

/* Main card */
.block-container {
    background: white;
    padding: 2rem;
    border-radius: 15px;
    box-shadow: 0px 8px 20px rgba(0,0,0,0.1);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #4facfe, #00f2fe);
    color: white;
}

/* Buttons */
.stButton>button {
    background: linear-gradient(90deg, #667eea, #764ba2);
    color: white;
    border-radius: 10px;
    height: 45px;
    font-weight: bold;
}

/* Inputs */
.stTextInput input, .stNumberInput input {
    border-radius: 10px;
}

/* Titles */
h1, h2, h3 {
    color: #2c3e50;
}

</style>
""", unsafe_allow_html=True)

# -------- LOAD MODEL --------
model = pickle.load(open("model.pkl", "rb"))
scaler = pickle.load(open("scaler.pkl", "rb"))
columns = pickle.load(open("columns.pkl", "rb"))

# -------- DATABASE --------
def create_user(username, password):
    conn = sqlite3.connect("loan.db")
    c = conn.cursor()
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = sqlite3.connect("loan.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    data = c.fetchone()
    conn.close()
    return data

def save_transaction(user, income, loan, result):
    conn = sqlite3.connect("loan.db")
    c = conn.cursor()
    c.execute("INSERT INTO transactions (username, income, loan_amount, result) VALUES (?, ?, ?, ?)",
              (user, income, loan, result))
    conn.commit()
    conn.close()

def get_all_history():
    conn = sqlite3.connect("loan.db")
    df = pd.read_sql("SELECT * FROM transactions", conn)
    conn.close()
    return df

# -------- SESSION --------
if "user" not in st.session_state:
    st.session_state.user = None

menu = st.sidebar.selectbox("Menu", ["Login", "Signup"])

# -------- SIGNUP --------
if menu == "Signup":
    st.markdown("## 📝 Create Account")

    new_user = st.text_input("Username")
    new_pass = st.text_input("Password", type="password")

    if st.button("Create Account"):
        try:
            create_user(new_user, new_pass)
            st.success("Account created! Please login.")
        except:
            st.error("Username already exists")

# -------- LOGIN --------
elif menu == "Login":
    st.markdown("## 🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)
        if user:
            st.session_state.user = username
            st.success(f"Welcome {username}")
            st.rerun()
        else:
            st.error("Invalid username or password")

# -------- MAIN APP --------
if st.session_state.user:

    st.sidebar.success(f"👤 {st.session_state.user}")

    # ROLE BASED MENU
    if st.session_state.user == "admin":
        page = st.sidebar.radio("Go to", ["Dashboard", "Predict", "History"])
    else:
        page = st.sidebar.radio("Go to", ["Predict"])

    # -------- DASHBOARD --------
    if page == "Dashboard":
        st.markdown("## 📊 Admin Dashboard")

        df = get_all_history()

        col1, col2, col3 = st.columns(3)
        col1.metric("Total", len(df))
        col2.metric("Approved", len(df[df["result"]=="Approved"]))
        col3.metric("Rejected", len(df[df["result"]=="Rejected"]))

    # -------- PREDICT --------
    elif page == "Predict":
        st.markdown("## 🤖 Loan Prediction")

        col1, col2 = st.columns(2)

        with col1:
            gender = st.selectbox("Gender", ["Male", "Female"])
            married = st.selectbox("Married", ["Yes", "No"])
            education = st.selectbox("Education", ["Graduate", "Not Graduate"])

        with col2:
            income = st.number_input("Applicant Income", 0)
            loan = st.number_input("Loan Amount", 0)
            credit = st.selectbox("Credit History", [1, 0])

        input_data = pd.DataFrame([{
            "Gender": gender,
            "Married": married,
            "Education": education,
            "ApplicantIncome": income,
            "LoanAmount": loan,
            "Credit_History": credit
        }])

        input_encoded = pd.get_dummies(input_data)
        input_encoded = input_encoded.reindex(columns=columns, fill_value=0)
        input_scaled = scaler.transform(input_encoded)

        if st.button("🚀 Predict"):

            # RULE-BASED + MODEL
            if credit == 0:
                result = "Rejected"
                st.error("❌ Loan Rejected")

            elif income < 20000 and loan > 300000:
                result = "Rejected"
                st.error("❌ Loan Rejected")

            else:
                pred = model.predict(input_scaled)

                if pred[0] == 1:
                    result = "Approved"
                    st.success("🎉 Loan Approved")
                else:
                    result = "Rejected"
                    st.error("❌ Loan Rejected")

            save_transaction(st.session_state.user, income, loan, result)

    # -------- HISTORY --------
    elif page == "History":
        st.markdown("## 📜 All Transactions")

        df = get_all_history()
        st.dataframe(df, use_container_width=True)

    # -------- LOGOUT --------
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()