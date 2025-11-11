import pandas as pd
import os
import base64

# Load parquet
df = pd.read_parquet("0001.parquet", engine="pyarrow")

# Take only the first 200 rows
subset = df.head(500)

# Create output folders
output_dir = "output500"
audio_dir = os.path.join(output_dir, "audio")
os.makedirs(audio_dir, exist_ok=True)

# CSV file path
text_csv = os.path.join(output_dir, "first_200_with_audio.csv")

rows_for_csv = []

for _, row in subset.iterrows():
    file_id = row["id"]
    audio_data = row["audio"]
    text_data = row["text"]

    # Handle different audio formats (dict / base64 / bytes)
    if isinstance(audio_data, dict):
        if isinstance(audio_data.get("bytes"), str):  # base64
            audio_bytes = base64.b64decode(audio_data["bytes"])
        else:
            audio_bytes = audio_data["bytes"]
    elif isinstance(audio_data, str):  # base64 string
        audio_bytes = base64.b64decode(audio_data)
    else:  # already bytes
        audio_bytes = audio_data

    # Save audio file
    audio_filename = f"{file_id}.wav"
    audio_path = os.path.join(audio_dir, audio_filename)
    with open(audio_path, "wb") as f:
        f.write(audio_bytes)

    # Collect row for CSV (relative path to audio file)
    rows_for_csv.append({
        "id": file_id,
        "text": text_data,
        "audio_file": f"audio/{audio_filename}"
    })

# Save id+text+audio_file CSV
pd.DataFrame(rows_for_csv).to_csv(text_csv, index=False, encoding="utf-8")

print("✅ Saved first 500 audio files and texts into 'output1/' folder")
