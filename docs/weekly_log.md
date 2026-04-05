# Weekly Project Progress Log

**Project Title:** Audio Analytics Pipeline  
**Student Name:** Mehtab Singh, Uttam Khatri, Sakshi Verma, Tarun Phogat  
**Course:** CSR327 - Advanced Data Pipeline and Transformation Using Azure

---

| Week | Dates (Approx) | Phase | Detailed Activities | Status | Evidence / Artifacts |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Week 1** | Nov 4 - Nov 10 | **Inception & Setup** | • Defined project scope and requirements.<br>• Created Azure Free Tier account.<br>• Set up Resource Group `AudioAnalytics-RG`.<br>• Provisioned Azure Storage Account `audioanalyticsstorage`.<br>• Created Blob Containters: `calls_audio`, `transcripts`.<br>• Initialized local Python environment and git repo. | ✅ Completed | • Azure Portal Screenshots<br>• `.env.example` file created |
| **Week 2** | Nov 11 - Nov 17 | **Backend Core (Ingestion)** | • Developed `upload_audio.py` using Azure SDK for Python.<br>• Implemented file watching logic to detect new local files.<br>• Verified secure upload to Azure Blob Storage.<br>• Handled authentication using connection strings.<br>• Created basic `app.py` Flask server skeleton. | ✅ Completed | • `upload_audio.py` source code<br>• Logs showing successful upload |
| **Week 3** | Nov 18 - Nov 24 | **Transcription Service** | • Provisioned Azure Speech Services resource.<br>• Developed `transcribe_audio.py` polling service.<br>• Integrated `azure-cognitiveservices-speech` SDK.<br>• Implemented async transcription for long audio files.<br>• Verified output: `.txt` files appearing in `transcripts` container. | ✅ Completed | • `transcribe_audio.py` source code<br>• Sample transcript text files |
| **Week 4** | Nov 25 - Dec 1 | **Frontend Development** | • Built `index.html` with basic upload form.<br>• Developed `style.css` with initial styling.<br>• Implemented `script.js` for handling file uploads via AJAX.<br>• Created `/analyze` endpoint in Flask for long-polling.<br>• Connected Frontend to Backend upload route. | ✅ Completed | • Frontend UI Screenshots (v1)<br>• `templates` and `static` folders |
| **Week 5** | Dec 2 - Dec 8 | **AI Integration & UI Refinement** | • Integrated Google Gemini 2.0 Flash Lite via `google-generativeai`.<br>• Created `sentiment.py` for LLM interaction.<br>• Engineered prompts to force valid JSON output (Sentiment, Topics).<br>• **UI Redesign:** Implemented 2-column sidebar layout.<br>• Added robust error handling and retry logic for API limits. | ✅ Completed | • `sentiment.py` source code<br>• JSON analysis results<br>• Modern UI Screenshots (v2) |
| **Week 6** | Dec 9 - Dec 15 | **Optimization & Finalization** | • **Caching:** Developed `result_service.py` to check `results` blob container before calling API.<br>• **Refactoring:** Moved logic out of `app.py` into modular services.<br>• **Testing:** Verified caching hit/miss scenarios.<br>• **Documentation:** Generated Project Report and Weekly Logs.<br>• Final end-to-end system test. | ✅ Completed | • `result_service.py`<br>• `project_report.md`<br>• Final Architecture Diagram |

---