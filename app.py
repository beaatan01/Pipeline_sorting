import streamlit as st
import pandas as pd

st.title("Pipeline Sorting Tool")

# 📂 Upload file
uploaded_file = st.file_uploader("Upload your pipeline file", type=["csv", "xlsx"])

if uploaded_file is not None:

    # ✅ Handle both CSV and Excel
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()

    # -----------------------------
    # ✅ CLEANING (make raw data usable)
    # -----------------------------
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    df = df.dropna(how="all")  # remove empty rows
    df = df.fillna("Unknown")  # avoid crashes

    # -----------------------------
    # ✅ COLUMN NORMALIZATION
    # (handles messy user spreadsheets)
    # -----------------------------
    column_map = {
        "sales_stage": "stage",
        "stage_name": "stage",
        "pipeline_stage": "stage",
        "deal_value": "amount",
        "deal_size": "amount",
        "opportunity_value": "amount",
        "company_name": "account",
        "client_name": "account",
    }

    df = df.rename(columns=column_map)

    # -----------------------------
    # ✅ VALIDATION (protects your app)
    # -----------------------------
    required_columns = ["stage", "amount"]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        st.error(f"❌ Missing required columns: {missing}")
        st.info("Make sure your file includes columns like Stage and Amount.")
        st.stop()

    # -----------------------------
    # ✅ CLEAN BUSINESS LOGIC
    # -----------------------------
    # remove bad rows automatically
    df = df[df["stage"] != "Closed Lost"]
    
    # convert amount safely
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["amount"])

    # -----------------------------
    # ✅ PROCESS FUNCTION
    # -----------------------------
    def generate_summaries(df):
        total_deals = len(df)
        total_value = df["amount"].sum()

        by_stage = df.groupby("stage")["amount"].sum().to_dict()

        return total_deals, total_value, by_stage

    total_deals, total_value, by_stage = generate_summaries(df)

    # -----------------------------
    # ✅ OUTPUT RESULTS (clean, no charts)
    # -----------------------------
    st.success("✅ File processed successfully!")

    st.subheader("Summary")
    st.write(f"**Total Deals:** {total_deals}")
    st.write(f"**Total Pipeline Value:** ${total_value:,.2f}")

    st.subheader("Value by Stage")
    for stage, value in by_stage.items():
        st.write(f"- {stage}: ${value:,.2f}")

    # -----------------------------
    # ✅ OPTIONAL: DOWNLOAD CLEANED DATA
    # -----------------------------
    cleaned_csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download cleaned data",
        data=cleaned_csv,
        file_name="cleaned_pipeline.csv",
        mime="text/csv"
    )

else:
    st.info("👆 Upload a CSV or Excel file to begin.")
