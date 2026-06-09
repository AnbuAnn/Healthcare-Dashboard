import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import mysql.connector
import openpyxl
from openpyxl.drawing.image import Image
# ---------------- PAGE CONFIG ----------------
st.set_page_config( page_title="Healthcare Dashboard", layout="wide")
# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
/* Main App Background */
.stApp {
    background-color: #f5f7fa;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #f5f7fa;
}

/* Sidebar Buttons */
section[data-testid="stSidebar"] .stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    height: 50px;
    width: 100%;
    font-size: 16px;
    font-weight: bold;
    border: none;
    margin-bottom: 10px;
}

/* Hover Effect */
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #1e40af;
    color: white;
}

/* Main Page Buttons */
div.stButton > button {
    background-color: #14b8a6;
    color: white;
    border-radius: 8px;
    height: 45px;
    border: none;
    font-size: 15px;
    font-weight: 600;
}

/* Hover */
div.stButton > button:hover {
    background-color: #0f766e;
    color: white;
}

/* Metric Cards */
[data-testid="metric-container"] {
    background-color: white;
    border-radius: 12px;
    padding: 15px;
    box-shadow: 0px 2px 10px rgba(0,0,0,0.1);
}

/* Headers */
h1, h2, h3 {
    color: #0f172a;
}

</style>
""", unsafe_allow_html=True)
# ---------------- TITLE ----------------

st.title("🏥 Healthcare Data Dashboard")

# ---------------- DATABASE ----------------

conn = sqlite3.connect(
    "healthcare.db",
    check_same_thread=False
)

cur = conn.cursor()

# ---------------- CREATE TABLES ----------------

cur.execute("""
CREATE TABLE IF NOT EXISTS claims(

    claim_id TEXT,
    patient_id TEXT,
    insurance_provider TEXT,
    claim_amount REAL,
    approved_amount REAL,
    claim_status TEXT,
    submission_date TEXT,
    payment_date TEXT,
    denial_reason TEXT,
    department TEXT,
    state TEXT
)
""")

conn.commit()

# ---------------- INSERT DEMO DATA ----------------

cur.execute("SELECT COUNT(*) FROM claims")
count = cur.fetchone()[0]
if count == 0:
    demo_claims = [
        (
            "CLM101",
            "P1001",
            "cigna Health",
            50000,
            45000,
            "Approved",
            "2026-05-01",
            "2026-05-05",
            "",
            "Cardiology",
            "Texas"
        ),

        (
            "CLM102",
            "P1002",
            " Aetna",
            30000,
            0,
            "Denied",
            "2026-05-02",
            "",
            "Missing Documents",
            "Neurology",
            "Washington"
        ),

        (
            "CLM103",
            "P1003",
            "UHC",
            45000,
            40000,
            "Approved",
            "2026-05-03",
            "2026-05-07",
            "",
            "Orthopedics",
            "California"
        )

    ]

    cur.executemany("""

    INSERT INTO claims(

        claim_id,
        patient_id,
        insurance_provider,
        claim_amount,
        approved_amount,
        claim_status,
        submission_date,
        payment_date,
        denial_reason,
        department,
        state

    )
    VALUES(?,?,?,?,?,?,?,?,?,?,?)
    """, demo_claims)
    conn.commit()

# ---------------- SIDEBAR ----------------

st.sidebar.title("📌 Menu")
if "menu" not in st.session_state:
    st.session_state["menu"] = "Dashboard"
if st.sidebar.button("📊 Dashboard"):
    st.session_state["menu"] = "Dashboard"
if st.sidebar.button("📁 Upload Data"):
    st.session_state["menu"] = "Upload Data"
if st.sidebar.button("🧹 Data Cleaning"):
    st.session_state["menu"] = "Data Cleaning"
if st.sidebar.button("📈 Charts"):
    st.session_state["menu"] = "Charts"
if st.sidebar.button("🔮 Forecast"):
    st.session_state["menu"] = "Forecast"
menu = st.session_state["menu"]

# ---------------- SESSION STATE ----------------

menu = st.session_state["menu"]
if "df" not in st.session_state:
    st.session_state.df = None
# ---------------- DASHBOARD ----------------
if menu == "Dashboard":
    st.header("📊 Dashboard")
    claims = pd.read_sql("SELECT * FROM claims",conn)
    total_claims = len(claims)
    total_claim_amount = claims["claim_amount"].sum()
    total_approved_amount = claims["approved_amount"].sum()
    approval_rate = 0
    if total_claim_amount != 0:
        approval_rate = (total_approved_amount / total_claim_amount) * 100

# ---------------- METRICS ----------------

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Claims",total_claims)
    col2.metric("Claim Amount",f"$ {total_claim_amount}")
    col3.metric("Approved Amount",f"$ {total_approved_amount}")
    col4.metric("Approval Rate",f"{approval_rate:.2f}%")

# ---------------- UPLOAD DATA ----------------

elif menu == "Upload Data":
    st.header("📁 Upload Data")
    upload_option = st.radio(
        "Select Data Source",
        [
            "Upload File",
            "SQL Server"
        ]
    )

 # ---------------- FILE UPLOAD ----------------

    if upload_option == "Upload File":
        uploaded_file = st.file_uploader("Upload Excel or CSV File",type=["xlsx", "csv"])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file,engine="openpyxl")
                st.session_state.df = df
                st.success("File Uploaded Successfully")
                st.subheader("Uploaded Data")
                st.dataframe(df)
            except Exception as e:
                st.error(f"Error : {e}")

    # ---------------- SQL SERVER ----------------

    elif upload_option == "SQL Server":
        st.header("🗄️ MySQL Connection")
        host = st.text_input("Host", "localhost")
        database = st.text_input("Database Name")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        # CONNECT BUTTON
        if st.button("Connect MySQL"):
            try:
                sql_conn = mysql.connector.connect(
                host=host,
                user=username,
                password=password,
                database=database)
                st.session_state["sql_conn"] = sql_conn
                st.success("Connected Successfully")
            except Exception as e:
                st.error(f"Connection Error : {e}")

        # AFTER CONNECTION
        if "sql_conn" in st.session_state:
            sql_conn = st.session_state["sql_conn"]
            query = "SHOW TABLES"
            tables = pd.read_sql(query, sql_conn)
            table_name = st.selectbox("Select Table",tables.iloc[:, 0])
        # LOAD DATA
            if st.button("Load Data"):
                df = pd.read_sql(f"SELECT * FROM {table_name}",sql_conn)
                st.session_state.df = df
                st.subheader("MySQL Data")
                st.dataframe(df)

# ---------------- DATA CLEANING ----------------
elif menu == "Data Cleaning":
    st.header("🧹 Data Cleaning")
    if st.session_state.df is not None:
        df = st.session_state.df
        st.subheader("Current Data")
        st.dataframe(df)
        # Remove Duplicates
        if st.button("Remove Duplicate Values"):
            df = df.drop_duplicates()
            st.session_state.df = df
            st.success("Duplicate Values Removed")
            st.dataframe(df)
        # Remove Null Values
        if st.button("Remove Null Values"):
            df = df.dropna()
            st.session_state.df = df
            st.success("Null Values Removed")
            st.dataframe(df)
        # Fill Null Values
        #st.subheader("Handle Null Values")
        # Convert columns to numeric if possible
        numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
        #numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
        # Select column
        selected_column = st.selectbox(
        "Select Numeric Column",
        numeric_cols)
  #--- Select method ---
        fill_method = st.selectbox(
        "Select Fill Method",
        [
        "Mean",
        "Median",
        "Not Available"
        ])
# Fill button
        if st.button("Fill Null Values"):
    # ---------- MEAN ----------
            if fill_method == "Mean":
                value = df[selected_column].mean()
                df[selected_column] = df[selected_column].fillna(value)
                st.success(f"Filled using Mean = {value}")
    # ---------- MEDIAN ----------
            elif fill_method == "Median":
                value = df[selected_column].median()
                df[selected_column] = df[selected_column].fillna(value)
                st.success(f"Filled using Median = {value}")
            else:
                df[selected_column] = df[selected_column].fillna("Not Available")
                st.success("Text null values filled with 'Not Available'")
            st.session_state.df = df
            st.dataframe(df)
    else:
     st.warning("Upload dataset first")

# ---------------- CHARTS ----------------

elif menu == "Charts":
    st.header("📈 Create Charts")
    if st.session_state.df is not None:
        df = st.session_state.df
        numeric_columns = df.select_dtypes(
            include=np.number
        ).columns.tolist()
        if len(numeric_columns) == 0:
            st.error("No Numeric Columns Found")
        else:
            x_axis = st.selectbox(
                "Select X-Axis",
                df.columns
            )
            y_axis = st.selectbox(
                "Select Y-Axis",
                numeric_columns
            )
            chart_type = st.selectbox(
                "Select Chart Type",
                [
                    "📈 Line Chart",
                    "📊 Bar Chart",
                    "🥧 Pie Chart"
                ]
            )
            if st.button("Generate Chart"):
                plt.clf()
                fig, ax = plt.subplots(figsize=(8, 5))

                # LINE CHART
                if chart_type == "📈 Line Chart":

                    ax.plot(
                        df[x_axis],
                        df[y_axis],
                        marker="o"
                    )

                    ax.set_title("Line Chart")

                # BAR CHART
                elif chart_type == "📊 Bar Chart":

                    ax.bar(
                        df[x_axis],
                        df[y_axis]
                    )

                    ax.set_title("Bar Chart")

                # PIE CHART
                elif chart_type == "🥧 Pie Chart":

                    pie_data = df.groupby(
                        x_axis
                    )[y_axis].sum()

                    ax.pie(
                        pie_data,
                        labels=pie_data.index,
                        autopct="%1.1f%%"
                    )

                    ax.set_title("Pie Chart")

                plt.xticks(rotation=45)

                ax.set_xlabel(x_axis)
                ax.set_ylabel(y_axis)

                st.pyplot(fig)

    else:
        st.warning("Upload dataset first")

# ---------------- FORECAST ----------------
elif menu == "Forecast":
    
    st.title("🔮 Sales Forecast")
    claims = pd.read_sql("SELECT * FROM claims",conn)
    if len(claims) < 2:
        st.warning("Not Enough Claim Data")
    else:
    # Approved Amount values
        y = claims["approved_amount"].values
    # X values
        x = np.arange(len(y))
    # Linear Regression
        slope, intercept = np.polyfit(x, y, 1)
    # Future prediction
        future_x = np.arange(len(y),len(y) + 7)
        predictions = (slope * future_x + intercept)
    # ---------------- CHART ----------------
    fig, ax = plt.subplots()
    ax.plot(
        x,
        y,
        marker="o",
        label="Current Claims"
    )
    ax.plot(
        future_x,
        predictions,
        marker="o",
        linestyle="dashed",
        label="Forecast"
    )
    ax.set_title("Healthcare Claim Forecast")
    ax.set_xlabel("Days")
    ax.set_ylabel("Approved Amount")
    ax.legend()
    st.pyplot(fig)
    # ---------------- FORECAST TABLE ----------------
    forecast_df = pd.DataFrame({
        "Day": future_x,
        "Predicted Approved Amount": predictions
    })
    st.dataframe(forecast_df)
    # ---------------- DOWNLOAD REPORT ----------------
    if st.button("📥 Download Excel Report"):
        output_file = "Healthcare_Report.xlsx"
        fig.savefig("forecast_chart.png", bbox_inches="tight")
        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            # Sheet 1 - Cleaned Data
            if st.session_state.df is not None:
                st.session_state.df.to_excel(writer,sheet_name="Cleaned_Data",index=False)
            else:
                pd.DataFrame().to_excel(writer,sheet_name="Cleaned_Data",index=False)
            # SHEET 2 -> ORIGINAL DATA
            current_data = st.session_state.df 
            current_data.to_excel(writer,sheet_name="Source_Data",index=False)
            # SHEET 3 -> FORECAST REPORT
            forecast_df.to_excel(writer,sheet_name="Forecast_Report",index=False)
        # Open workbook
        wb = openpyxl.load_workbook(output_file)
        ws = wb["Forecast_Report"]
        # Add title
        ws["E2"] = "Forecast Chart"
        # Insert chart image
        img = Image("forecast_chart.png")
        img.width = 600
        img.height = 350
        ws.add_image(img, "E4")
        wb.save(output_file)
        # DOWNLOAD BUTTON
        with open(output_file, "rb") as file:
            st.download_button(
            label="⬇️ Download Report",
            data=file,
            file_name="Healthcare_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")