import boto3
import os
from config import AWS_ACCESS_KEY, AWS_SECRET_KEY, AWS_REGION, S3_BUCKET

# -------------------------
# INIT S3 CLIENT
# -------------------------
s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

# -------------------------
# CHECK FILE EXISTS IN S3
# -------------------------
def file_exists_s3(s3_key):
    try:
        s3_client.head_object(Bucket=S3_BUCKET, Key=s3_key)
        return True
    except Exception:
        return False


# -------------------------
# UPLOAD SINGLE FILE
# -------------------------
def upload_file_to_s3(file_path, s3_key):
    """
    Upload file and confirm it exists in S3
    """
    try:
        s3_client.upload_file(file_path, S3_BUCKET, s3_key)

        # verify upload
        s3_client.head_object(Bucket=S3_BUCKET, Key=s3_key)

        url = f"https://{S3_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{s3_key}"
        print(f"☁️ Uploaded: {url}")

        return url

    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return None


# -------------------------
# UPLOAD ALL CHUNKS
# -------------------------
def upload_chunks_folder(local_folder, s3_base_path="ad_clips"):
    """
    Upload all videos preserving folder structure
    """

    uploaded_files = []

    for root, dirs, files in os.walk(local_folder):
        for file in files:

            if file.endswith((".mp4", ".avi", ".mov")):

                file_path = os.path.join(root, file)

                relative_path = os.path.relpath(file_path, local_folder)
                s3_key = f"{s3_base_path}/{relative_path.replace(os.sep, '/')}"

                url = upload_file_to_s3(file_path, s3_key)

                if url:
                    uploaded_files.append({
                        "file": file,
                        "s3_key": s3_key,
                        "s3_url": url
                    })

    print("🎉 Upload completed!")
    return uploaded_files


# -------------------------
# TEST RUN
# -------------------------
if __name__ == "__main__":

    LOCAL_CHUNKS_FOLDER = r"E:\Jio_Advision\ad_chunks_with_boxes"

    results = upload_chunks_folder(LOCAL_CHUNKS_FOLDER)

    for r in results:
        print(r)