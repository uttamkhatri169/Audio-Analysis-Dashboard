import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

load_dotenv()
conn_str = os.getenv("AZURE_CONN_STRING")
container_name = os.getenv("CONTAINER_NAME", "audio-files")

blob_service_client = BlobServiceClient.from_connection_string(conn_str)
container_client = blob_service_client.get_container_client(container_name)

uploaded_files = set()

# --- Helper Functions ---

def is_file_ready(file_path):
    try:
        with open(file_path, 'rb'):
            return True
    except PermissionError:
        return False

def wait_until_ready(file_path, timeout=10):
    start_time = time.time()
    while time.time() - start_time < timeout:
        if is_file_ready(file_path):
            return True
        time.sleep(1)
    return False

def upload_to_azure(file_path):
    file_name = os.path.basename(file_path)

    if file_name in uploaded_files or not file_name.endswith(('.mp3', '.wav', '.m4a')):
        return

    if not wait_until_ready(file_path):
        return

    try:
        print(f"Uploading: {file_name} ...")
        blob_client = container_client.get_blob_client(file_name)
        with open(file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=False)
        uploaded_files.add(file_name)
        print(f"✅ Uploaded '{file_name}' successfully!")
    except Exception as e:
        if "BlobAlreadyExists" in str(e):
            uploaded_files.add(file_name)
        else:
            print(f"❌ Error uploading {file_name}: {e}")

# --- Folder Watcher ---

class AudioFolderHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            upload_to_azure(event.src_path)

def sync_existing_files(local_folder="calls_audio"):
    """Upload any existing audio files when the script starts."""
    if not os.path.exists(local_folder):
        os.makedirs(local_folder)
        return

    for file_name in os.listdir(local_folder):
        if file_name.endswith(('.mp3', '.wav', '.m4a')):
            file_path = os.path.join(local_folder, file_name)
            upload_to_azure(file_path)

# --- Main ---

def main():
    folder_to_watch = "calls_audio"

    print("📁 Initializing folder watcher...")
    sync_existing_files(folder_to_watch)

    event_handler = AudioFolderHandler()
    observer = Observer()
    observer.schedule(event_handler, folder_to_watch, recursive=False)
    observer.start()

    print(f"👀 Watching folder '{folder_to_watch}' for new audio files...")
    try:
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
