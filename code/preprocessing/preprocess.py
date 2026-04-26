import pandas as pd
from sklearn.model_selection import train_test_split
import os
from backend.utils.text_cleaner import clean_text

# for absolute path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# for creating processed data folder
save_dir = os.path.join(project_root, "data/processed")
os.makedirs(save_dir, exist_ok=True)

# for loading dataset
dataset_path = os.path.join(project_root, "data/raw/English_Dataset_whole.xlsx")
df = pd.read_excel(dataset_path)

text_col = 'text'
label_col = 'Label'

df = df.dropna(subset=[text_col, label_col])

# use consolidated text cleaner
df[text_col] = df[text_col].apply(clean_text)

# for mapping labels
df[label_col] = df[label_col].replace({
    'sensitive': 'risk',
    'non-sensitive': 'safe'
})

# for splitting dataset

train_df, temp_df = train_test_split(
    df, test_size=0.3, random_state=42, stratify=df[label_col]
)

val_df, test_df = train_test_split(
    temp_df, test_size=0.5, random_state=42, stratify=temp_df[label_col]
)

print(f"Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}")


# save splits (raw text)
cols_to_keep = [text_col, label_col]

train_df[cols_to_keep].to_csv(f"{save_dir}/train.csv", index=False)
val_df[cols_to_keep].to_csv(f"{save_dir}/val.csv", index=False)
test_df[cols_to_keep].to_csv(f"{save_dir}/test.csv", index=False)

print("Splits saved to data/processed/")
