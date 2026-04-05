import os
import time
import sys
import shutil
import subprocess
import atexit
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv
import sentiment
import result_service

# Load env variables
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'calls_audio'

# Azure Setup
AZURE_CONN_STRING = os.getenv("AZURE_CONN_STRING")
TRANSCRIPT_CONTAINER = "transcripts" 
processed_transcripts = set()

if not AZURE_CONN_STRING:
    print("⚠️ AZURE_CONN_STRING not found. Azure integration will fail.")

blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONN_STRING) if AZURE_CONN_STRING else None
transcript_container_client = blob_service_client.get_container_client(TRANSCRIPT_CONTAINER) if blob_service_client else None

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'audio' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['audio']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({'message': 'File uploaded successfully', 'filename': filename})

@app.route('/analyze/<filename>', methods=['GET'])
def analyze(filename):
    if not transcript_container_client:
        return jsonify({'error': 'Azure not configured'}), 500

    # 1. OPTIMIZATION: Check cache via result_service
    cached_data = result_service.get_cached_result(filename)
    if cached_data:
        return jsonify(cached_data)

    transcript_filename = os.path.splitext(filename)[0] + ".txt"
    print(f"🔍 Waiting for transcript: {transcript_filename}...")

    if transcript_filename in processed_transcripts:
        return jsonify({"status": "done", "message": "Transcript already processed"}), 200

    start_time = time.time()
    timeout = 60

    while time.time() - start_time < timeout:
        try:
            blob_client = transcript_container_client.get_blob_client(transcript_filename)

            if blob_client.exists():
                print(f"✅ Transcript found! Downloading...")
                download_stream = blob_client.download_blob()
                transcript_text = download_stream.readall().decode('utf-8')

                analytics = sentiment.analyze_sentiment(transcript_text)
                
                # Save JSON to cache via result_service
                result_service.save_result(filename, analytics)

                processed_transcripts.add(transcript_filename)

                return jsonify(analytics)
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ Error polling Azure: {e}")
            return jsonify({'error': str(e)}), 500

    print(f"⏳ Timeout waiting for {transcript_filename}")
    return jsonify({'status': 'processing', 'message': 'Still processing, please try again.'}), 202


if __name__ == '__main__':
    processes = []
    
    def cleanup():
        print("🛑 Shutting down background services...")
        for p in processes:
            p.terminate()

    atexit.register(cleanup)

    # Start background services (since use_reloader=False, we run this once directly)
    print("🚀 Starting background services...")
    try:
        p1 = subprocess.Popen([sys.executable, "upload_audio.py"])
        p2 = subprocess.Popen([sys.executable, "transcribe_audio.py"])
        processes.extend([p1, p2])
    except Exception as e:
        print(f"❌ Failed to start background services: {e}")

    app.run(debug=True, use_reloader=False)
