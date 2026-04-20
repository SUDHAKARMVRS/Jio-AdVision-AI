import yt_dlp

def download_video(url, output_path="videos/%(title)s.%(ext)s"):
    ydl_opts = {
        'outtmpl': output_path,
        'format': 'mp4'
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = ydl.prepare_filename(info)

    return file_path

if __name__ == "__main__":
    video_url = "https://www.youtube.com/watch?v=wOJXM--_bFQ"  # Replace with actual URL
    downloaded_file = download_video(video_url)
    print(f"Video downloaded to: {downloaded_file}")