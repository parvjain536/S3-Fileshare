#  app.py  —  S3 File Sharing Backend (Flask + boto3)
#  Run:  python app.py


from flask import Flask, request, jsonify
from flask_cors import CORS
import boto3
from botocore.exceptions import ClientError
import os
import uuid
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

REGION = os.getenv('AWS_REGION')
BUCKET = os.getenv('S3_BUCKET_NAME')

# Fix: use region-specific endpoint so presigned URLs point to
# s3.ap-south-1.amazonaws.com instead of the global s3.amazonaws.com
s3 = boto3.client(
    's3',
    aws_access_key_id     = os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key = os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name           = REGION,
    endpoint_url          = f'https://s3.{REGION}.amazonaws.com'
)


# ── ROUTE 1 ── Health check ──────────────────────────────────────────────────
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'status' : 'Flask is running!',
        'bucket' : BUCKET,
        'region' : REGION
    })


# ── ROUTE 2 ── Get a pre-signed URL to UPLOAD a file ────────────────────────
@app.route('/upload-url', methods=['GET'])
def get_upload_url():
    filename = request.args.get('filename')
    filetype = request.args.get('filetype')

    if not filename or not filetype:
        return jsonify({'error': 'filename and filetype are required'}), 400

    key = f"uploads/{uuid.uuid4()}_{filename}"

    try:
        response = s3.generate_presigned_post(
            Bucket     = BUCKET,
            Key        = key,
            Fields     = {"Content-Type": filetype},
            Conditions = [{"Content-Type": filetype}],
            ExpiresIn  = 300
        )
        return jsonify({
            'uploadUrl' : response['url'],
            'fields'    : response['fields'],
            'key'       : key
        })

    except ClientError as e:
        return jsonify({'error': str(e)}), 500


# ── ROUTE 3 ── Get a pre-signed URL to SHARE / DOWNLOAD a file ──────────────
@app.route('/share-url', methods=['GET'])
def get_share_url():
    key     = request.args.get('key')
    expires = int(request.args.get('expires', 3600))

    if not key:
        return jsonify({'error': 'key is required'}), 400

    try:
        share_url = s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': BUCKET, 'Key': key},
            ExpiresIn=expires
        )
        return jsonify({'url': share_url, 'expiresIn': expires})

    except ClientError as e:
        return jsonify({'error': str(e)}), 500


# ── ROUTE 4 ── List all uploaded files ──────────────────────────────────────
@app.route('/files', methods=['GET'])
def list_files():
    try:
        response = s3.list_objects_v2(Bucket=BUCKET, Prefix='uploads/')
        files = []
        for obj in response.get('Contents', []):
            files.append({
                'key'          : obj['Key'],
                'name'         : obj['Key'].split('_', 1)[-1],
                'size'         : obj['Size'],
                'lastModified' : obj['LastModified'].isoformat()
            })
        return jsonify({'files': files})

    except ClientError as e:
        return jsonify({'error': str(e)}), 500


# ── ROUTE 5 ── Delete a file ─────────────────────────────────────────────────
@app.route('/delete', methods=['DELETE'])
def delete_file():
    key = request.args.get('key')
    if not key:
        return jsonify({'error': 'key is required'}), 400

    try:
        s3.delete_object(Bucket=BUCKET, Key=key)
        return jsonify({'success': True, 'deleted': key})

    except ClientError as e:
        return jsonify({'error': str(e)}), 500


# ── Start the server ──────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("\n✅ Flask server starting...")
    print(f"   Open browser at: http://localhost:5000")
    print(f"   Bucket : {BUCKET}")
    print(f"   Region : {REGION}\n")
    app.run(debug=True, port=5000)
