import os
import json
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

load_dotenv()

AZURE_CONN_STRING = os.getenv("AZURE_CONN_STRING")
RESULTS_CONTAINER = "results"

blob_service_client = BlobServiceClient.from_connection_string(AZURE_CONN_STRING) if AZURE_CONN_STRING else None
results_container_client = blob_service_client.get_container_client(RESULTS_CONTAINER) if blob_service_client else None

def get_cached_result(filename):
    if not results_container_client:
        return None
        
    try:
        result_blob_name = os.path.splitext(filename)[0] + ".json"
        
        blob_client = results_container_client.get_blob_client(result_blob_name)
        
        if blob_client.exists():
            print(f"⚡ Cache Hit! Found existing results for {filename}. Downloading...")
            download_stream = blob_client.download_blob()
            data = json.loads(download_stream.readall().decode('utf-8'))
            return data
            
    except Exception as e:
        print(f"⚠️ Error checking cache for {filename}: {e}")
        
    return None

def save_result(filename, data):
    if not results_container_client:
        return False

    try:
        if not results_container_client.exists():
            results_container_client.create_container()

        result_blob_name = os.path.splitext(filename)[0] + ".json"
        print(f"💾 Saving results to {RESULTS_CONTAINER}/{result_blob_name}...")

        result_blob_client = results_container_client.get_blob_client(result_blob_name)
        result_blob_client.upload_blob(json.dumps(data, indent=2), overwrite=True)
        print(f"✅ Results saved successfully.")
        return True
        
    except Exception as e:
        print(f"⚠️ Failed to upload results to Azure: {e}")
        return False
