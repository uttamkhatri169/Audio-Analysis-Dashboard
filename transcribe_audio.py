import os
import time
import tempfile
from azure.storage.blob import BlobServiceClient
import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine


load_dotenv()
speech_key = os.getenv("AZURE_SPEECH_KEY")
speech_region = os.getenv("AZURE_REGION")
conn_str = os.getenv("AZURE_CONN_STRING")

# Containers
audio_container = "audio-files"
transcript_container = "transcripts"
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()
def redact_text(text):
    results = analyzer.analyze(text=text, language="en")
    if not results:
        return text

    anonymized = anonymizer.anonymize(text=text, analyzer_results=results)
    return anonymized.text


if not all([speech_key, speech_region, conn_str]):
    raise ValueError("❌ Missing Azure credentials. Check your .env file (AZURE_SPEECH_KEY, AZURE_REGION, AZURE_CONN_STRING).")

# Azure setup
blob_service_client = BlobServiceClient.from_connection_string(conn_str)
audio_container_client = blob_service_client.get_container_client(audio_container)
transcript_container_client = blob_service_client.get_container_client(transcript_container)

# To avoid reprocessing
processed_files = set()

def transcribe_audio_from_blob(blob_name):
    print(f"\n🎙️ Transcribing: {blob_name}")

    transcript_name = os.path.splitext(blob_name)[0] + ".txt"
    existing_transcripts = [t.name for t in transcript_container_client.list_blobs()]
    if transcript_name in existing_transcripts:
        processed_files.add(blob_name)
        return

    temp_dir = tempfile.gettempdir()
    audio_path = os.path.join(temp_dir, f"temp_{blob_name}")

    with open(audio_path, "wb") as audio_file:
        audio_blob = audio_container_client.download_blob(blob_name)
        audio_file.write(audio_blob.readall())

    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)
    audio_config = speechsdk.audio.AudioConfig(filename=audio_path)
    recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    all_results = []

    def handle_final_result(evt):
        if evt.result.text:
            all_results.append(evt.result.text)

    recognizer.recognized.connect(handle_final_result)

    done = False
    def stop_cb(evt):
        nonlocal done
        done = True

    recognizer.session_stopped.connect(stop_cb)
    recognizer.canceled.connect(stop_cb)

    print("🕒 Starting continuous transcription...")
    recognizer.start_continuous_recognition()
    while not done:
        time.sleep(0.5)
    recognizer.stop_continuous_recognition()

    if all_results:
        raw_text = " ".join(all_results)
        print("🧹 Removing Personal Information")
        redacted_text = redact_text(raw_text)
        transcript_container_client.upload_blob(transcript_name, redacted_text, overwrite=True)
        print(f"✅ Transcript saved as '{transcript_name}' in '{transcript_container}' container.")
    else:
        print("⚠️ No speech recognized in this file.")

    # Cleanup
    try:
        time.sleep(0.5)
        os.remove(audio_path)
    except PermissionError:
        print()
    except Exception as e:
        print()
    processed_files.add(blob_name)

def watch_for_new_audio():
    print(f"👀 Watching Azure container '{audio_container}' for new audio files...")
    while True:
        try:
            blobs = list(audio_container_client.list_blobs())
            for blob in blobs:
                if blob.name not in processed_files and blob.name.endswith(('.wav', '.mp3', '.m4a')):
                    transcribe_audio_from_blob(blob.name)
            time.sleep(10)  # check every 10 seconds
        except KeyboardInterrupt:
            print("\n🛑 Stopped by user.")
            break
        except Exception as e:
            print(f"⚠️ Watcher error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    print("📁 Azure Speech Transcription Watcher Started!")
    watch_for_new_audio()
