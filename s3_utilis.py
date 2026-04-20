import boto3
from config import AWS_ACCESS_KEY, AWS_SECRET_KEY, AWS_REGION, S3_BUCKET

s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

def upload_to_s3(file_obj, file_name):
    try:
        s3_client.upload_fileobj(
            file_obj,
            S3_BUCKET,
            f"raw-videos/{file_name}"
        )
        return f"https://{S3_BUCKET}.s3.{AWS_REGION}.amazonaws.com/raw-videos/{file_name}"
    except Exception as e:
        print("S3 Upload Error:", e)
        return None

if __name__ == "__main__":
    # Test upload
    with open("E:\\Jio_Advision\\U_Video\\RCB vs GT IPL 2023 highlights.mp4", "rb") as f:
        url = upload_to_s3(f, "E:\\Jio_Advision\\U_Video\\RCB vs GT IPL 2023 highlights.mp4.mp4")
        print("Uploaded URL:", url)