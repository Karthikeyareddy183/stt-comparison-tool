import yt_dlp
import os
from pathlib import Path

def download_audio_from_youtube(urls, output_dir="downloaded_audio"):
    """
    Download audio from a list of YouTube URLs
    
    Args:
        urls (list): List of YouTube URLs
        output_dir (str): Directory to save the audio files
    """
    
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Configure yt-dlp options for audio extraction
    ydl_opts = {
        'format': 'bestaudio/best',  # Download best audio quality
        'extractaudio': True,        # Extract audio only
        'audioformat': 'mp3',        # Convert to mp3
        'outtmpl': f'{output_dir}/%(title)s.%(ext)s',  # Output filename template
        'noplaylist': True,          # Don't download playlists
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',  # Audio quality (192 kbps)
        }],
    }
    
    # Initialize yt-dlp
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        successful_downloads = 0
        failed_downloads = 0
        
        print(f"Starting download of {len(urls)} videos...")
        print("-" * 50)
        
        for i, url in enumerate(urls, 1):
            try:
                print(f"[{i}/{len(urls)}] Downloading: {url}")
                ydl.download([url])
                successful_downloads += 1
                print(f"✓ Successfully downloaded audio from: {url}")
                
            except Exception as e:
                failed_downloads += 1
                print(f"✗ Failed to download {url}: {str(e)}")
            
            print("-" * 30)
        
        # Summary
        print("\nDownload Summary:")
        print(f"Successful downloads: {successful_downloads}")
        print(f"Failed downloads: {failed_downloads}")
        print(f"Audio files saved in: {os.path.abspath(output_dir)}")

def main():
    # List of YouTube URLs - Replace these with your actual URLs
    youtube_urls = [
        "https://www.youtube.com/watch?v=IByKfXes0jY",
        "https://www.youtube.com/watch?v=pYCRA2TX8Lo",
        "https://www.youtube.com/watch?v=pYCRA2TX8Lo",
        "https://www.youtube.com/watch?v=kX8duQjehOM",
        "https://www.youtube.com/watch?v=0fOeZPnN_q4",
        "https://www.youtube.com/watch?v=9Aw93hmBt9M",
        "https://www.youtube.com/watch?v=_LsrXNrps-k",
        "https://www.youtube.com/watch?v=XqZsoesa55w",
        "https://youtu.be/MR5XSOdjKMA?si=uvUff2JEC0eoDxHM",
        "https://www.youtube.com/watch?v=dWMERmTv5z0",
        "https://www.youtube.com/watch?v=TOErm2ygYpc",
        "https://www.youtube.com/watch?v=cNU5gxxSjT8",
        "https://www.youtube.com/watch?v=GVPSeDn-77I",
        "https://www.youtube.com/watch?v=hq3yfQnllfQ",
        "https://www.youtube.com/watch?v=lZvRMdcpzP0",
        
        
        # Add your YouTube URLs here
        # You can add up to 20-25 URLs as needed
    ]
    
    # Alternative: Read URLs from a text file
    # Uncomment the lines below if you want to read URLs from a file
    """
    try:
        with open('youtube_urls.txt', 'r') as f:
            youtube_urls = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print("youtube_urls.txt file not found. Using hardcoded URLs.")
    """
    
    # Download audio from all URLs
    download_audio_from_youtube(youtube_urls, "downloaded_audio")

if __name__ == "__main__":
    main()

# Additional utility functions

def download_single_audio(url, output_dir="downloaded_audio"):
    """Download audio from a single YouTube URL"""
    download_audio_from_youtube([url], output_dir)

def create_urls_file():
    """Create a sample URLs file"""
    sample_urls = [
        "# Add your YouTube URLs here, one per line",
        "# Lines starting with # are comments and will be ignored",
        "https://www.youtube.com/watch?v=YOUR_VIDEO_ID_1",
        "https://www.youtube.com/watch?v=YOUR_VIDEO_ID_2",
        "# Add more URLs as needed"
    ]
    
    with open('youtube_urls.txt', 'w') as f:
        f.write('\n'.join(sample_urls))
    
    print("Created youtube_urls.txt file. Edit it with your YouTube URLs.")