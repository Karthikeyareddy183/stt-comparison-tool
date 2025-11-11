import yt_dlp
import os
from pathlib import Path

def time_to_seconds(time_str):
    """
    Convert time string (HH:MM:SS or MM:SS) to seconds
    
    Args:
        time_str (str): Time in format "HH:MM:SS" or "MM:SS" or "SS"
    
    Returns:
        int: Time in seconds
    """
    parts = time_str.split(':')
    if len(parts) == 3:  # HH:MM:SS
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    elif len(parts) == 2:  # MM:SS
        return int(parts[0]) * 60 + int(parts[1])
    else:  # SS
        return int(parts[0])

def download_audio_segments(url, segments, output_dir="audio_segments"):
    """
    Download specific segments from a YouTube video
    
    Args:
        url (str): YouTube URL
        segments (list): List of dictionaries with segment info
            Format: [{'start': 'MM:SS', 'end': 'MM:SS', 'name': 'filename'}, ...]
        output_dir (str): Directory to save the audio files
    """
    
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"Downloading {len(segments)} segments from: {url}")
    print("-" * 60)
    
    successful_downloads = 0
    failed_downloads = 0
    
    for i, segment in enumerate(segments, 1):
        try:
            start_time = segment['start']
            end_time = segment['end']
            filename = segment['name']
            
            # Convert times to seconds for duration calculation
            start_seconds = time_to_seconds(start_time)
            end_seconds = time_to_seconds(end_time)
            duration = end_seconds - start_seconds
            
            print(f"[{i}/{len(segments)}] Downloading: {filename}")
            print(f"Time: {start_time} - {end_time} (Duration: {duration}s)")
            
            # Configure yt-dlp options for segment extraction
            ydl_opts = {
                'format': 'bestaudio/best',
                'extractaudio': True,
                'audioformat': 'mp3',
                'outtmpl': f'{output_dir}/{filename}.%(ext)s',
                'noplaylist': True,
                'postprocessor_args': [
                    '-ss', start_time,  # Start time
                    '-t', str(duration)  # Duration
                ],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }
            
            # Download the segment
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            successful_downloads += 1
            print(f"✓ Successfully downloaded: {filename}.mp3")
            
        except Exception as e:
            failed_downloads += 1
            print(f"✗ Failed to download segment '{segment.get('name', 'Unknown')}': {str(e)}")
        
        print("-" * 40)
    
    # Summary
    print("\nDownload Summary:")
    print(f"Successful downloads: {successful_downloads}")
    print(f"Failed downloads: {failed_downloads}")
    print(f"Audio segments saved in: {os.path.abspath(output_dir)}")

def download_multiple_videos_with_segments(video_segments, output_dir="audio_segments"):
    """
    Download segments from multiple YouTube videos
    
    Args:
        video_segments (dict): Dictionary with URLs as keys and segment lists as values
        output_dir (str): Directory to save the audio files
    """
    
    total_segments = sum(len(segments) for segments in video_segments.values())
    print(f"Total segments to download: {total_segments}")
    print("=" * 60)
    
    for video_url, segments in video_segments.items():
        print(f"\nProcessing video: {video_url}")
        download_audio_segments(video_url, segments, output_dir)
        print("=" * 60)

def main():
    # Example 1: Single video with multiple segments
    youtube_url = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
    
    # Define your segments here - Replace with your actual timestamps and names
    segments = [
        {
            'start': '0:30',      # Start at 30 seconds
            'end': '1:45',        # End at 1 minute 45 seconds
            'name': 'intro_song'  # Custom filename (will be saved as intro_song.mp3)
        },
        {
            'start': '2:15',
            'end': '3:30',
            'name': 'main_theme'
        },
        {
            'start': '5:00',
            'end': '6:20',
            'name': 'background_music'
        },
        {
            'start': '8:45',
            'end': '10:00',
            'name': 'outro_music'
        }
        # Add more segments as needed
    ]
    
    # Download segments from single video
    download_audio_segments(youtube_url, segments)
    
    # Example 2: Multiple videos with different segments each
    """
    video_segments = {
        "https://www.youtube.com/watch?v=VIDEO_ID_1": [
            {'start': '0:30', 'end': '1:45', 'name': 'video1_segment1'},
            {'start': '3:00', 'end': '4:15', 'name': 'video1_segment2'}
        ],
        "https://www.youtube.com/watch?v=VIDEO_ID_2": [
            {'start': '1:00', 'end': '2:30', 'name': 'video2_segment1'},
            {'start': '5:20', 'end': '6:45', 'name': 'video2_segment2'}
        ]
    }
    
    # Uncomment to use multiple videos
    # download_multiple_videos_with_segments(video_segments)
    """

def create_segments_template():
    """Create a template file for easier segment management"""
    template = '''# YouTube Audio Segments Template
# Format: URL|start_time|end_time|filename
# Times can be in format: HH:MM:SS, MM:SS, or SS
# Example:
# https://www.youtube.com/watch?v=VIDEO_ID|0:30|1:45|intro_song
# https://www.youtube.com/watch?v=VIDEO_ID|2:15|3:30|main_theme

# Add your segments below:
https://www.youtube.com/watch?v=YOUR_VIDEO_ID|0:30|1:45|segment1
https://www.youtube.com/watch?v=YOUR_VIDEO_ID|2:00|3:15|segment2
'''
    
    with open('segments.txt', 'w') as f:
        f.write(template)
    print("Created segments.txt template file.")

def load_segments_from_file(filename='segments.txt'):
    """Load segments from a text file"""
    segments_by_video = {}
    
    try:
        with open(filename, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line and not line.startswith('#'):
                    try:
                        parts = line.split('|')
                        if len(parts) == 4:
                            url, start, end, name = parts
                            url = url.strip()
                            
                            if url not in segments_by_video:
                                segments_by_video[url] = []
                            
                            segments_by_video[url].append({
                                'start': start.strip(),
                                'end': end.strip(),
                                'name': name.strip()
                            })
                        else:
                            print(f"Warning: Invalid format on line {line_num}")
                    except Exception as e:
                        print(f"Error parsing line {line_num}: {e}")
        
        return segments_by_video
    
    except FileNotFoundError:
        print(f"File {filename} not found.")
        return {}

# Utility function for batch processing
def process_segments_file():
    """Process segments from file"""
    segments_data = load_segments_from_file()
    if segments_data:
        download_multiple_videos_with_segments(segments_data)
    else:
        print("No segments found or file doesn't exist.")
        print("Run create_segments_template() to create a template file.")

if __name__ == "__main__":
    # Uncomment one of these options:
    
    # Option 1: Use the main function with hardcoded segments
    main()
    
    # Option 2: Create a template file for easier management
    # create_segments_template()
    
    # Option 3: Process segments from file
    # process_segments_file()