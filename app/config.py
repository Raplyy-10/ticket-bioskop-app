import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ticketra_super_secret_key'
    AWS_ENDPOINT_URL = os.environ.get('AWS_ENDPOINT_URL') or 'http://127.0.0.1:4566'
    AWS_S3_PUBLIC_URL = os.environ.get('AWS_S3_PUBLIC_URL') or 'http://localhost:4566'
    AWS_ACCESS_KEY = 'test'
    AWS_SECRET_KEY = 'test'
    AWS_REGION = 'us-east-1'
    S3_BUCKET = 'ticketra-assets'
