import pandas as pd
from docx import Document
import utils
# --- CONFIG ---
USERNAME = utils.USERNAME
csv_file = f"{USERNAME}_tweets.csv"    # your CSV file
word_file = f"{USERNAME}.docx" # output Word file
text_column = "text"      # the column name in CSV

# --- Read CSV ---
df = pd.read_csv(csv_file)

# --- Create Word Document ---
doc = Document()
doc.add_heading("Extracted Texts", level=1)

# --- Add each text entry to Word ---
if text_column in df.columns:
    for i, text in enumerate(df[text_column].dropna(), start=1):
        doc.add_paragraph(f"{i}. {text}")
else:
    print(f"Column '{text_column}' not found in CSV")

# --- Save Word File ---
doc.save(word_file)
print(f"✅ Data from '{text_column}' saved into {word_file}")
