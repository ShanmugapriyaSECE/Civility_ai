import pandas as pd

def add_derived_labels(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds engineered labels while preserving original labels.
    """

    # Check required columns
    required = ["toxic", "insult", "severe_toxic", "threat", "obscene"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # ---- Derived Labels ----
    df["cyberbullying"] = ((df["toxic"] == 1) & (df["insult"] == 1)).astype(int)

    df["harassment"] = ((df["insult"] == 1) & (df["severe_toxic"] == 1)).astype(int)

    df["threat_label"] = df["threat"].astype(int)

    df["profanity"] = ((df["obscene"] == 1) | (df["insult"] == 1)).astype(int)

    return df


# -------------------------------
# LOAD DATA
# -------------------------------
train_df = pd.read_csv(r"C:\Users\Acer\Documents\projects\Civility.ai\team40\backend\train.csv")


# -------------------------------
# APPLY ONLY TO TRAIN
# -------------------------------
train_df = add_derived_labels(train_df)

# -------------------------------
# SAVE FULL DATASET (RECOMMENDED)
# -------------------------------
train_df.to_csv("train_derived_full.csv", index=False)

# -------------------------------
# OPTIONAL: CREATE CLEAN TRAINING DATA
# -------------------------------
train_clean = train_df[[
    "comment_text",
    "cyberbullying",
    "harassment",
    "threat_label",
    "profanity"
]]

train_clean.to_csv("train_derived_clean.csv", index=False)


print("✅ Done!")
print("Saved:")
print("- train_derived_full.csv (with original + new labels)")
print("- train_derived_clean.csv (for training)")
