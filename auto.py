import os
import requests
import json
import time
import csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AudioTranscriptionProcessor:
    def __init__(self, deepgram_api_key, output_csv_path):
        """
        Initialize the processor with necessary credentials
        
        Args:
            deepgram_api_key (str): Your Deepgram API key
            output_csv_path (str): Path where the CSV file will be saved
        """
        self.deepgram_api_key = deepgram_api_key
        self.output_csv_path = output_csv_path
    
    def transcribe_audio_file(self, audio_file_path):
        """
        Transcribe a single audio file using Deepgram API
        
        Args:
            audio_file_path (str): Path to the audio file
            
        Returns:
            tuple: (voice_id, transcribed_text, success)
        """
        voice_id = Path(audio_file_path).stem  # Get filename without extension
        
        try:
            # Deepgram API endpoint
            url = "https://api.deepgram.com/v1/listen"
            
            headers = {
                "Authorization": f"Token {self.deepgram_api_key}",
                "Content-Type": "audio/*"  # Adjust based on your audio format
            }
            
            # Parameters for transcription
            params = {
                "model": "nova-3",  # Use latest Deepgram model
                "smart_format": "true",
                "punctuate": "true",
                "language": "en"  # Adjust language as needed
            }
            
            # Read and send audio file
            with open(audio_file_path, 'rb') as audio_file:
                response = requests.post(
                    url,
                    headers=headers,
                    params=params,
                    data=audio_file,
                    timeout=300  # 5 minute timeout
                )
            
            if response.status_code == 200:
                result = response.json()
                # Extract transcribed text
                transcript = result['results']['channels'][0]['alternatives'][0]['transcript']
                logger.info(f"Successfully transcribed {voice_id}")
                return voice_id, transcript, True
            else:
                logger.error(f"Error transcribing {voice_id}: {response.status_code} - {response.text}")
                return voice_id, f"Error: {response.status_code}", False
                
        except Exception as e:
            logger.error(f"Exception transcribing {voice_id}: {str(e)}")
            return voice_id, f"Error: {str(e)}", False
    
    def save_to_csv(self, data_rows):
        """
        Save transcription results to CSV file
        
        Args:
            data_rows (list): List of [voice_id, text] rows
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(self.output_csv_path), exist_ok=True)
            
            # Write to CSV file
            with open(self.output_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow(['voice_id', 'text'])
                
                # Write all transcription results
                for row in data_rows:
                    writer.writerow(row)
            
            logger.info(f"Successfully saved {len(data_rows)} transcriptions to {self.output_csv_path}")
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {str(e)}")
            raise
    
    def process_audio_files(self, audio_directory, max_workers=5):
        """
        Process all audio files in the directory
        
        Args:
            audio_directory (str): Directory containing audio files
            max_workers (int): Number of concurrent threads for processing
            
        Returns:
            list: Results of all transcriptions
        """
        # Get all audio files
        audio_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.aac'}
        audio_files = [
            f for f in Path(audio_directory).iterdir()
            if f.is_file() and f.suffix.lower() in audio_extensions
        ]
        
        if not audio_files:
            logger.error(f"No audio files found in {audio_directory}")
            return []
        
        logger.info(f"Found {len(audio_files)} audio files to process")
        
        results = []
        
        # Process files concurrently
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all transcription tasks
            future_to_file = {
                executor.submit(self.transcribe_audio_file, str(audio_file)): audio_file
                for audio_file in audio_files
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_file):
                audio_file = future_to_file[future]
                try:
                    voice_id, text, success = future.result()
                    results.append([voice_id, text])
                    
                    if success:
                        logger.info(f"✓ Completed: {voice_id}")
                    else:
                        logger.warning(f"✗ Failed: {voice_id}")
                        
                except Exception as e:
                    logger.error(f"Error processing {audio_file}: {str(e)}")
                    results.append([audio_file.stem, f"Processing error: {str(e)}"])
        
        return results
    
    def run_full_pipeline(self, audio_directory, max_workers=5):
        """
        Run the complete pipeline: transcribe all files and save to CSV
        
        Args:
            audio_directory (str): Directory containing audio files
            max_workers (int): Number of concurrent threads
        """
        logger.info("Starting audio transcription pipeline...")
        
        # Process all audio files
        results = self.process_audio_files(audio_directory, max_workers)
        
        if results:
            # Save to CSV file
            logger.info("Saving transcriptions to CSV...")
            self.save_to_csv(results)
            
            # Print summary
            successful = sum(1 for row in results if not row[1].startswith("Error:"))
            failed = len(results) - successful
            
            logger.info("Pipeline completed!")
            logger.info(f"Summary: {successful} successful, {failed} failed transcriptions")
            logger.info(f"Results saved to: {self.output_csv_path}")
        else:
            logger.error("No results to save")

def main():
    """
    Main function to run the transcription pipeline
    """
    # Configuration - Get API key from environment variable or set directly
    DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY", "2bc99f78312157bb1e017a2596b45c71bfe5f6ba")  # Replace with your API key
    
    # For Windows paths, use one of these methods:
    # Method 1: Raw string (prefix with r)
    AUDIO_DIRECTORY = r"C:\Users\Acer\STT Testing\output500\audio"  # Directory with your 50 audio files
    
    # Output CSV file path
    OUTPUT_CSV_PATH = r"C:\Users\Acer\STT Testing\transcriptions500.csv"
    
    # Validate configuration
    if not os.path.exists(AUDIO_DIRECTORY):
        logger.error(f"Audio directory not found: {AUDIO_DIRECTORY}")
        return
    
    if DEEPGRAM_API_KEY == "YOUR_DEEPGRAM_API_KEY":
        logger.error("Please set your Deepgram API key")
        return
    
    # Initialize processor
    processor = AudioTranscriptionProcessor(
        deepgram_api_key=DEEPGRAM_API_KEY,
        output_csv_path=OUTPUT_CSV_PATH
    )
    
    # Run the pipeline
    processor.run_full_pipeline(
        audio_directory=AUDIO_DIRECTORY,
        max_workers=3  # Adjust based on your Deepgram plan limits
    )

if __name__ == "__main__":
    main()