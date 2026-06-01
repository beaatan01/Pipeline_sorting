import pandas as pd
import math
 
# ----------------------------
# CONFIG
# ----------------------------
INPUT_FILE = "data.csv"
 
BUSINESS_UNITS = {
    "Clinical": "Clinical",
    "CSG": "Casualty",     # rename
    "PPO": "PPO",
    "Specialty": "Specialty",
    "Pharmacy": "Pharmacy"
}
 
# ----------------------------
# FORMAT FUNCTION
# ----------------------------
def format_value(val):
    if val >= 1_000_000:
        return f"${val/1_000_000:.1f}M"
    else:
        rounded = int(round(val / 1000.0)) * 1000
        return f"${int(rounded/1000)}K"
 
# ----------------------------
# SENTENCE BUILDER
# ----------------------------
def build_sentence(df, label):
    if df.empty:
        return "ERROR IDENTIFYING RED ZONE OPPORTUNITIES"
 
    # Aggregate by account
    grouped = df.groupby("Account Name", as_index=False)["CPQ ACV"].sum()
 
    # Sort & take top 3
    top = grouped.sort_values("CPQ ACV", ascending=False).head(3)
 
    if top.empty:
        return "ERROR IDENTIFYING RED ZONE OPPORTUNITIES"
 
    # Format output
    formatted = [
        f"{row['Account Name']} ({format_value(row['CPQ ACV'])})"
        for _, row in top.iterrows()
    ]
 
    # Build sentence
    if len(formatted) == 1:
        accounts_str = formatted[0]
    elif len(formatted) == 2:
        accounts_str = f"{formatted[0]}, and {formatted[1]}"
    else:
        accounts_str = f"{formatted[0]}, {formatted[1]}, and {formatted[2]}"
 
    return f"Notable red zone opportunities include {accounts_str}."
 
 
# ----------------------------
# MAIN LOGIC
# ----------------------------
def generate_summaries(file_path):
    df = pd.read_csv(file_path)
 
    # Standardize column names (optional safety)
    df.columns = df.columns.str.strip()
 
    # Apply filters
    df_filtered = df[
        (df["Stage"] == "Submit Contract & Negotiate") &
        (df["Type"] != "True-up")
    ].copy()
 
    results = {}
 
    # Process each business unit
    for rgo_value, output_label in BUSINESS_UNITS.items():
        bu_df = df_filtered[df_filtered["RGO Product"] == rgo_value]
 
        sentence = build_sentence(bu_df, output_label)
        results[output_label] = sentence
 
    return results
 
 
# ----------------------------
# RUN SCRIPT
# ----------------------------
if __name__ == "__main__":
    summaries = generate_summaries(INPUT_FILE)
 
    for bu, sentence in summaries.items():
        print(f"{bu}: {sentence}")