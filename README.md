# S3 FileShare

A file sharing web app built with Python (Flask) and AWS S3.

## Tech Stack
- Python + Flask (backend)
- HTML / CSS / JavaScript (frontend)
- AWS S3 (file storage)
- AWS IAM (security)

## Features
- Drag & drop file upload directly to AWS S3
- Generate secure expiring share links
- Download and delete files
- Real-time upload progress

## Setup
1. pip install flask boto3 flask-cors python-dotenv
2. Rename .env.example to .env and fill in your AWS credentials
3. python app.py
4. Open index.html with Live Server