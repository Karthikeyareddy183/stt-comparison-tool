# # test_speechbrain_fixed.py

# import torch
# import sounddevice as sd
# import soundfile as sf
# import numpy as np
# import os
# from speechbrain.inference.separation import SepformerSeparation as separator

# # --- Configuration ---
# # The sample rate the model expects (do not change)
# SAMPLE_RATE = 16000
# # Name of the folder to save audio files
# OUTPUT_FOLDER = "audio_test_output"
# # Set the recording duration in seconds
# RECORD_SECONDS = 5


# def record_and_enhance():
#     """
#     Records audio from the microphone for a fixed duration, saves the original,
#     enhances it using SpeechBrain, and saves the cleaned version.
#     """
#     print("Loading SpeechBrain model... (This may take a moment on first run)")
#     try:
#         model = separator.from_hparams(
#             source="speechbrain/sepformer-wham16k-enhancement",
#             savedir="pretrained_models/sepformer-wham16k-enhancement"
#         )
#         print("Model loaded successfully.")
#     except Exception as e:
#         print(f"Error loading model: {e}")
#         print("Please ensure you have a stable internet connection.")
#         return

#     # Create the output directory if it doesn't exist
#     if not os.path.exists(OUTPUT_FOLDER):
#         os.makedirs(OUTPUT_FOLDER)
#         print(f"Created directory: {OUTPUT_FOLDER}")

#     # --- 1. Record Audio from Microphone for a Fixed Duration ---
#     print("\n--------------------------------------------------")
#     print(
#         f"Recording for {RECORD_SECONDS} seconds... Speak into your microphone.")

#     # The sd.rec() function records audio for a specified number of frames
#     total_frames = int(RECORD_SECONDS * SAMPLE_RATE)
#     original_audio = sd.rec(
#         total_frames, samplerate=SAMPLE_RATE, channels=1, dtype='float32')

#     # Wait for the recording to complete
#     sd.wait()

#     print(
#         f"Recording complete. Total duration: {len(original_audio) / SAMPLE_RATE:.2f} seconds.")

#     # --- 2. Save the Original Audio ---
#     original_filepath = os.path.join(OUTPUT_FOLDER, "original_audio.wav")
#     sf.write(original_filepath, original_audio, SAMPLE_RATE)
#     print(f"Original audio saved to: {original_filepath}")

#     # --- 3. Enhance the Audio with SpeechBrain ---
#     print("Applying noise cancellation...")

#     # FIX: Squeeze the audio to remove the channel dimension (shape: 80000, 1 -> 80000)
#     # then add a batch dimension (shape: 80000 -> 1, 80000)
#     audio_tensor = torch.from_numpy(original_audio.squeeze()).unsqueeze(0)

#     # Perform enhancement.
#     enhanced_tensor = model.separate_batch(audio_tensor)

#     # Convert the enhanced tensor back to a NumPy array for saving.
#     enhanced_audio = enhanced_tensor.squeeze(0).cpu().numpy()

#     print("Noise cancellation complete.")

#     # --- 4. Save the Cleaned Audio ---
#     cleaned_filepath = os.path.join(OUTPUT_FOLDER, "cleaned_audio.wav")

#     if enhanced_audio.ndim > 1:
#         enhanced_audio = enhanced_audio.flatten()

#     sf.write(cleaned_filepath, enhanced_audio, SAMPLE_RATE)
#     print(f"Cleaned audio saved to: {cleaned_filepath}")
#     print("\n--------------------------------------------------")
#     print("Process finished. You can now listen to the files in the 'audio_test_output' folder.")


# if __name__ == "__main__":
#     record_and_enhance()

# test_speechbrain_fixed.py

# import torch
# import sounddevice as sd
# import soundfile as sf
# import numpy as np
# import os
# from speechbrain.inference.enhancement import Enhancement

# # --- Configuration ---
# # The sample rate the model expects (do not change)
# SAMPLE_RATE = 16000
# # Name of the folder to save audio files
# OUTPUT_FOLDER = "audio_test_output"
# # Set the recording duration in seconds
# RECORD_SECONDS = 5


# def record_and_enhance():
#     """
#     Records audio from the microphone for a fixed duration, saves the original,
#     enhances it using SpeechBrain, and saves the cleaned version.
#     """
#     print("Loading SpeechBrain noise reduction model... (This may take a moment on first run)")
#     try:
#         model = Enhancement.from_hparams(
#             source="speechbrain/metricgan-plus-voicebank",
#             savedir="pretrained_models/metricgan-plus-voicebank"
#         )
#         print("Model loaded successfully.")
#     except Exception as e:
#         print(f"Error loading model: {e}")
#         print("Please ensure you have a stable internet connection.")
#         return

#     # Create the output directory if it doesn't exist
#     if not os.path.exists(OUTPUT_FOLDER):
#         os.makedirs(OUTPUT_FOLDER)
#         print(f"Created directory: {OUTPUT_FOLDER}")

#     # --- 1. Record Audio from Microphone for a Fixed Duration ---
#     print("\n--------------------------------------------------")
#     print(
#         f"Recording for {RECORD_SECONDS} seconds... Speak into your microphone.")

#     # The sd.rec() function records audio for a specified number of frames
#     total_frames = int(RECORD_SECONDS * SAMPLE_RATE)
#     original_audio = sd.rec(
#         total_frames, samplerate=SAMPLE_RATE, channels=1, dtype='float32')

#     # Wait for the recording to complete
#     sd.wait()

#     print(
#         f"Recording complete. Total duration: {len(original_audio) / SAMPLE_RATE:.2f} seconds.")

#     # --- 2. Save the Original Audio ---
#     original_filepath = os.path.join(OUTPUT_FOLDER, "original_audio.wav")
#     sf.write(original_filepath, original_audio, SAMPLE_RATE)
#     print(f"Original audio saved to: {original_filepath}")

#     # --- 3. Enhance the Audio with SpeechBrain ---
#     print("Applying noise reduction...")

#     # Remove channel dimension if present
#     audio_tensor = torch.from_numpy(original_audio.squeeze())

#     # Perform noise reduction
#     enhanced_tensor = model.enhance(audio_tensor, SAMPLE_RATE)

#     # Convert the enhanced tensor back to a NumPy array for saving.
#     enhanced_audio = enhanced_tensor.cpu().numpy()

#     print("Noise reduction complete.")

#     # --- 4. Save the Cleaned Audio ---
#     cleaned_filepath = os.path.join(OUTPUT_FOLDER, "cleaned_audio.wav")

#     if enhanced_audio.ndim > 1:
#         enhanced_audio = enhanced_audio.flatten()

#     sf.write(cleaned_filepath, enhanced_audio, SAMPLE_RATE)
#     print(f"Cleaned audio saved to: {cleaned_filepath}")
#     print("\n--------------------------------------------------")
#     print("Process finished. You can now listen to the files in the 'audio_test_output' folder.")


# if __name__ == "__main__":
#     record_and_enhance()


import torch
import sounddevice as sd
import soundfile as sf
import numpy as np
import os
# --- CHANGE 1: Import the correct class from the correct module ---
from speechbrain.pretrained import SpectralMaskEnhancement
# --- Configuration ---
# The sample rate the model expects (do not change)
SAMPLE_RATE = 16000
# Name of the folder to save audio files
OUTPUT_FOLDER = "audio_test_output"
# Set the recording duration in seconds
RECORD_SECONDS = 5


def record_and_enhance():
    """
    Records audio from the microphone for a fixed duration, saves the original,
    enhances it using SpeechBrain, and saves the cleaned version.
    """
    print("Loading SpeechBrain noise reduction model... (This may take a moment on first run)")
    try:
        # --- CHANGE 2: Use the new class name to load the model ---
        model = SpectralMaskEnhancement.from_hparams(
            source="speechbrain/metricgan-plus-voicebank",
            savedir="pretrained_models/metricgan-plus-voicebank"
        )
        print("Model loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}")
        print("Please ensure you have a stable internet connection.")
        return

    # Create the output directory if it doesn't exist
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"Created directory: {OUTPUT_FOLDER}")

    # --- 1. Record Audio from Microphone for a Fixed Duration ---
    print("\n--------------------------------------------------")
    print(
        f"Recording for {RECORD_SECONDS} seconds... Speak into your microphone.")

    # The sd.rec() function records audio for a specified number of frames
    total_frames = int(RECORD_SECONDS * SAMPLE_RATE)
    original_audio = sd.rec(
        total_frames, samplerate=SAMPLE_RATE, channels=1, dtype='float32')

    # Wait for the recording to complete
    sd.wait()

    print(
        f"Recording complete. Total duration: {len(original_audio) / SAMPLE_RATE:.2f} seconds.")

    # --- 2. Save the Original Audio ---
    original_filepath = os.path.join(OUTPUT_FOLDER, "original_audio.wav")
    sf.write(original_filepath, original_audio, SAMPLE_RATE)
    print(f"Original audio saved to: {original_filepath}")

    # --- 3. Enhance the Audio with SpeechBrain ---
    print("Applying noise reduction...")

    # Squeeze the audio to remove the channel dimension
    audio_tensor = torch.from_numpy(original_audio.squeeze())

    # --- CHANGE 3: The enhancement method and its inputs have changed ---
    # The new interface expects a batch of audio, so we add a dimension with .unsqueeze(0)
    # It also needs the relative lengths of the audio in the batch.
    enhanced_tensor = model.enhance_batch(
        audio_tensor.unsqueeze(0), lengths=torch.tensor([1.0]))

    # Convert the enhanced tensor back to a NumPy array for saving.
    # We also remove the batch dimension with .squeeze(0)
    enhanced_audio = enhanced_tensor.squeeze(0).cpu().numpy()

    print("Noise reduction complete.")

    # --- 4. Save the Cleaned Audio ---
    cleaned_filepath = os.path.join(OUTPUT_FOLDER, "cleaned_audio.wav")

    # This check is good practice, but the output should already be 1D
    if enhanced_audio.ndim > 1:
        enhanced_audio = enhanced_audio.flatten()

    sf.write(cleaned_filepath, enhanced_audio, SAMPLE_RATE)
    print(f"Cleaned audio saved to: {cleaned_filepath}")
    print("\n--------------------------------------------------")
    print("Process finished. You can now listen to the files in the 'audio_test_output' folder.")


if __name__ == "__main__":
    record_and_enhance()
