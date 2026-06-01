import streamlit as st
import pandas as pd

st.title("Pipeline Sorting Tool")

# 👇 This creates the upload box on your site
uploaded_file = st.file_uploader("Upload your pipeline CSV", type=["csv"])

if uploaded_file is not None:
    # 👇 Reads the uploaded file
    df = pd.read_csv(uploaded_file)

    st.success("File uploaded successfully!")
    
    # Show preview
    st.subheader("Preview of Data")
    st.dataframe(df.head())

    # 👇 your function here
    summaries = generate_summaries(df)

    st.subheader("Summaries")
    st.write(summaries)

else:
    st.info("Please upload a CSV file to begin.")