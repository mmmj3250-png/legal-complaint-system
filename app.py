import streamlit as st
import pandas as pd
import plotly.express as px
from database import init_db, add_complaint, get_all_complaints, get_frequent_professionals
from ai_utils import calculate_priority, extract_patterns

# Page configuration
st.set_page_config(
    page_title="Legal Complaint System",
    page_icon="⚖️",
    layout="wide"
)

# ========== BACKGROUND IMAGE ==========
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://i.postimg.cc/SK2zznSq/1bcbd89ed28c35c1aba66321df3668c2.jpg");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }

    /* White transparent overlay so text remains readable */
    .stApp::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(255, 255, 255, 0.78);
        z-index: 0;
    }

    /* Keep all content above the overlay */
    .stApp > header,
    .stApp > div {
        position: relative;
        z-index: 1;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Initialize database
init_db()

# Sidebar navigation
st.sidebar.title("⚖️ Legal Complaint Portal")
page = st.sidebar.radio("Navigate", ["File a Complaint", "Admin Dashboard", "About"])

# -------------------- PAGE 1: File a Complaint --------------------
if page == "File a Complaint":
    st.title("File a Legal Complaint")
    st.write("Separate pathways for complaints against **Advocates** and **Magistrates**.")

    complaint_type = st.radio(
        "Who are you filing a complaint against?",
        ["Advocate", "Magistrate"],
        horizontal=True
    )
    complaint_type = complaint_type.lower()

    with st.form("complaint_form"):
        st.subheader("1. Professional Details")
        professional_name = st.text_input("Full name of the Advocate / Magistrate *")
        professional_id = st.text_input("Bar Council ID or Judicial ID (optional)")

        st.subheader("2. Your Details + Simulated KYC")
        complainant_name = st.text_input("Your full name")
        complainant_phone = st.text_input("Your phone number")
        kyc_ok = st.checkbox("I have completed the phone-based identity verification (simulated KYC)")

        st.subheader("3. Complaint Description")
        description = st.text_area("Please describe the issue in detail *", height=150)

        submitted = st.form_submit_button("Submit Complaint", type="primary")

        if submitted:
            if not professional_name or not description:
                st.error("Professional name and description are required.")
            else:
                priority = calculate_priority(description, complaint_type)

                data = {
                    "complaint_type": complaint_type,
                    "professional_name": professional_name.strip(),
                    "professional_id": professional_id.strip(),
                    "complainant_name": complainant_name.strip(),
                    "complainant_phone": complainant_phone.strip(),
                    "kyc_verified": 1 if kyc_ok else 0,
                    "description": description.strip(),
                    "priority_score": priority
                }

                add_complaint(data)
                st.success(f"✅ Complaint submitted successfully!\n\n**Priority Score: {priority:.0f} / 100**")
                st.balloons()

# -------------------- PAGE 2: Admin Dashboard --------------------
elif page == "Admin Dashboard":
    st.title("Admin Dashboard – Analytics & Management")

    df = get_all_complaints()

    if df.empty:
        st.info("No complaints have been filed yet. Go to 'File a Complaint' to add some test data.")
    else:
        insights = extract_patterns(df)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Complaints", insights["total"])
        col2.metric("Against Advocates", insights["advocates"])
        col3.metric("Against Magistrates", insights["magistrates"])
        col4.metric("High Priority (≥70)", insights["high_priority"])

        st.markdown("---")

        c1, c2 = st.columns(2)

        with c1:
            fig = px.pie(df, names="complaint_type", title="Complaints by Type")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            fig2 = px.histogram(df, x="priority_score", nbins=10, title="Priority Score Distribution")
            st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Most Frequently Reported Professionals")
        freq_df = get_frequent_professionals()
        st.dataframe(freq_df, use_container_width=True)

        st.subheader("All Complaints")
        st.dataframe(
            df[["id", "complaint_type", "professional_name", "priority_score", "status", "created_at", "description"]],
            use_container_width=True
        )

# -------------------- PAGE 3: About --------------------
else:
    st.title("About This Prototype")
    st.markdown("""
    This is a beginner-friendly prototype of a digital system for filing legal complaints 
    against magistrates and advocates.

    ### Features included:
    - Separate filing forms for Advocates and Magistrates
    - Simple AI-style priority scoring based on keywords
    - Simulated KYC verification
    - Central database using SQLite
    - Admin dashboard with analytics and pattern detection

    ### How the current "AI" works:
    It looks for strong words like corruption, bribe, threat, bias, etc. 
    and gives a higher priority score. This can later be upgraded to a real AI model.
    """)

st.sidebar.markdown("---")
st.sidebar.caption("Prototype built with Streamlit + Python + GitHub")
