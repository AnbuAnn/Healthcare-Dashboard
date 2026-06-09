import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Healthcare Analyzer")

st.title("📊 Healthcare Data Analyzer")

uploaded_file = st.file_uploader(
    "Upload Excel File",
    type=["xlsx"]
)

if uploaded_file is not None:

    try:
        # Read Excel
        df = pd.read_excel(uploaded_file, engine="openpyxl")

        st.success("File Uploaded Successfully")

        # Show data
        st.subheader("📋 Uploaded Data")
        st.dataframe(df)

        # ---------------- CLEANING ----------------

        if st.button("Remove Duplicate Values"):
            df = df.drop_duplicates()
            st.success("Duplicates Removed")
            st.dataframe(df)

        if st.button("Remove Null Values"):
            df = df.dropna()
            st.success("Null Values Removed")
            st.dataframe(df)

        if st.button("Fill Null Values"):
            df = df.fillna("Not Available")
            st.success("Null Values Filled")
            st.dataframe(df)

        # ---------------- CHARTS ----------------

        st.subheader("📈 Create Charts")

        x_axis = st.selectbox(
            "Select X-Axis",
            df.columns
        )

        numeric_columns = df.select_dtypes(
            include=["number"]
        ).columns.tolist()

        # CHECK numeric columns
        if len(numeric_columns) == 0:
            st.error("No numeric columns found in dataset")
        else:

            y_axis = st.selectbox(
                "Select Y-Axis",
                numeric_columns
            )

            # ---------- LINE CHART ----------

            if st.button("Create Line Chart"):

                fig, ax = plt.subplots()

                ax.plot(df[x_axis], df[y_axis])

                ax.set_xlabel(x_axis)
                ax.set_ylabel(y_axis)
                ax.set_title("Line Chart")

                plt.xticks(rotation=45)

                st.pyplot(fig)

            # ---------- BAR CHART ----------

            if st.button("Create Bar Chart"):

                fig, ax = plt.subplots()

                ax.bar(df[x_axis], df[y_axis])

                ax.set_xlabel(x_axis)
                ax.set_ylabel(y_axis)
                ax.set_title("Bar Chart")

                plt.xticks(rotation=45)

                st.pyplot(fig)

            # ---------- PIE CHART ----------

            if st.button("Create Pie Chart"):

                pie_data = df.groupby(x_axis)[y_axis].sum()

                fig, ax = plt.subplots()

                ax.pie(
                    pie_data,
                    labels=pie_data.index,
                    autopct="%1.1f%%"
                )

                ax.set_title("Pie Chart")

                st.pyplot(fig)

    except Exception as e:
        st.error(f"Error: {e}")

else:
    st.info("Please upload an Excel file")