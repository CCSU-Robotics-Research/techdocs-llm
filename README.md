# LLM in Workforce: Knowledge Capture and Transfer

Video → Tech Docs utilizing AI for technical documentation creation and human input to insert images.

The Video to Technical Documentation Generator is a web application that converts instructional videos into illustrated work instructions. It extracts audio with FFmpeg, transcribes the recording and generates instructions through the OpenAI API, and lets the user select keyframes from the uploaded video. The user can review and edit the document in the browser before downloading it.

The React/TypeScript frontend communicates with the Python backend through FastAPI endpoints. Uvicorn runs the API server, while Vite runs the frontend during local development. The web application preserves the original desktop application's processing functions and adds processing-stage feedback, document editing, a connection indicator, and a light/dark mode toggle.

## Usage:

The browser upload interface accepts .mov, .mp4, .avi, and .mkv files. A supported extension does not guarantee that a file contains readable video or an audio track so processing can still fail for invalid media contents.

1. Start both servers using the Setup instructions below and open the frontend URL printed by Vite in your terminal on localhost.
2. Drag and drop a video or click **Browse Files**, then **Confirm Video**. The homepage connection indicator checks whether the backend responds when the page loads.
3. Review the file information and add or modify the context. The default context contains ABB robotics terminology. Click **Process Video** to upload the video and begin processing.
4. Follow the stage indicator while audio is extracted, transcribed, and turned into documentation. The percentage represents workflow milestones, not a measured fraction of processing time as time may vary depending on video length.
5. For each image prompt, select the candidate keyframe that best illustrates the instruction prompt. If needed, choose **Select Multiple Images** and select two candidates to extract nine new images between their timestamps for further choices.
6. Confirm the completed image selections to open the document editor. Click **Edit Document** to change the content, **Done Editing** to save, or **Cancel** to discard changes since the last save. **Finish** saves pending edits before opening the download page. A failed save keeps the edits on screen so the user can retry.
7. Select a file format and click **Download Documentation**. Downloads use the latest saved edits when present and can be done in your file format(s) of choice.

Available download formats:

- **HTML:** A ZIP containing the HTML document and its referenced keyframe JPGs.
- **Markdown:** A ZIP containing the Markdown document and its referenced keyframe JPGs. Saved HTML edits are converted back to Markdown when needed.
- **PDF:** A single PDF rendered from the document with its images.
- **Word:** A single .docx file converted from the PDF. Its layout may differ from the HTML preview.

Extract HTML and Markdown ZIPs before opening them, and keep the document beside its image files. Files are downloaded according to the browser's settings. Enable the browser's option to ask where to save files if you want to choose a destination for each download.

**Note:** Processing requires an internet connection and an OpenAI API key with access to the models configured in `backend/transcribe.py`. API usage may incur charges. Processing time and cost depend on the input, configured models, and service response time. For context, a 10 minute video costs about $0.30 and will take roughly 10 minutes.

# Follow the steps below in order:

## System/OS Package Requirements:

Clone this Git repository to your local machine.

```bash
git clone https://github.com/CCSU-Robotics-Research/techdocs-llm.git
cd techdocs-llm
git switch develop
```

Windows 10/11, macOS or Linux are required for this system to operate.

Install the following before setting up the application:

- **Python:** Python 3.11 or newer, with a version supported by the packages in `requirements.txt`. On Windows, enable **Add Python to PATH** during installation. Verify with `python --version`; on Linux, use `python3 --version`.
- **Node.js and npm:** Install from [Node.js](https://nodejs.org/). The installed Vite version requires Node.js 20.19+ on the 20.x line or 22.12+ on newer lines. Verify with `node --version` and `npm --version`. See [Vite requirements](https://vite.dev/guide/).
- **FFmpeg:** Install the [FFmpeg executable](https://ffmpeg.org/download.html) and ensure it is on PATH. On Windows, use the project's existing `winget install ffmpeg` approach or the FFmpeg download instructions; on Debian/Ubuntu, use `sudo apt install ffmpeg`. Restart your terminal after changing PATH, then verify with `ffmpeg -version`. The executable and the `ffmpeg-python` wrapper are separate requirements. Do not install the unrelated Python package named `ffmpeg`.
- **Pango and WeasyPrint system libraries:** Required for PDF and Word exports. Installing the Python package alone may not install these libraries. Follow the [WeasyPrint installation instructions](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation) for your operating system.


For the current WeasyPrint Python-library setup on Windows:

1. Install [MSYS2](https://www.msys2.org/) using its default options.
2. In the **MSYS2 UCRT64** shell, install Pango:

   ```bash
   pacman -S mingw-w64-ucrt-x86_64-pango
   ```

3. Close the MSYS2 shell. If WeasyPrint cannot locate its DLLs, set the following in the PowerShell session used to start the backend, adjusting the path to your installation:

   ```powershell
   $env:WEASYPRINT_DLL_DIRECTORIES = "C:\msys64\ucrt64\bin"
   ```

See [WeasyPrint missing-library troubleshooting](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#missing-library) for other configurations. Linux and macOS require their corresponding native libraries; use the instructions for your distribution.

## Python Package Requirements:

To install all the below requirements, use pip install -r requirements.txt, or use pip install package-name and install each package separately.

- **ffmpeg-python:** Python wrapper for the installed FFmpeg executable.
- **openai:** Client for backend transcription and instruction-generation API requests.
- **pydub:** Loads and segments audio before transcription.
- **markdown:** Converts generated Markdown into HTML.
- **fastapi:** Exposes the Python backend as HTTP endpoints and provides interactive API documentation.
- **uvicorn:** Runs the FastAPI application.
- **python-multipart:** Parses the uploaded video and context form fields.
- **nh3:** Sanitizes edited HTML before it is saved.
- **markdownify:** Converts saved HTML edits back into Markdown for Markdown exports.
- **weasyprint:** Renders HTML and images as PDF; also requires native system libraries.
- **pdf2docx:** Converts the PDF into a Word document.
- **audioop-lts:** Supplies audio-operation compatibility for newer Python versions used with pydub.
- **python-dotenv:** Loads the backend's API key from a root `.env` file.
- **pillow, tkinterdnd2, tkinterweb:** Retained for the legacy desktop/image workflow. The React frontend displays browser images without these desktop widgets.

## Setup:

### OpenAI API key

Create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

The backend loads this file through `load_dotenv()`. Alternatively, set the environment variable in the terminal where you will start Uvicorn.

Windows PowerShell:

```powershell
$env:OPENAI_API_KEY = "your_api_key_here"
```

Linux/macOS:

```bash
export OPENAI_API_KEY='your_api_key_here'
```

These terminal commands apply to that shell session; keep it open to run the backend. Check that the variable is set without printing the key:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API key configured:', bool(os.getenv('OPENAI_API_KEY')))"
```

**Do not put the API key in React code or commit it to GitHub.** `.env` is ignored by Git. The current backend reads the key from the environment; there is no need to edit `transcribe.py` with a key or organization placeholder.

### Start the API server

From the repository root, with the Python environment active:

```bash
python -m uvicorn backend.main:app --reload
```

Wait for **Application startup complete**. To inspect the variety of endpoints or the API status you can navigate to /docs and /health respectively on the localhost server for `{"status":"healthy"}`. There is no homepage route at `/`; a 404 there does not mean the API failed to start.

The `backend.main:app` import points to `app` in `backend/main.py`. Run the command from the repository root. `--reload` is for local development. See [FastAPI server documentation](https://fastapi.tiangolo.com/deployment/manually/).

### Install and start the frontend

Open a second terminal in the repository root:

```bash
cd frontend
npm run dev
```

Open the local URL printed by Vite and leave both terminals running. 

The homepage connection light checks the API on page load. If it reports the processing service is unavailable, check the backend terminal, start the server if needed, and refresh the page. A healthy response confirms API availability, not valid LLM credentials or converter installation.

### Start both servers simultaneously

The Python script "run.py" can be used to run both servers with one command, simplifying the time and effort it takes to start the application. Use the command 'python run.py' in the root of the repository to run this script and start both servers simultaneously.

### Development checks and common issues

Run the frontend's configured checks from `frontend/`:

```bash
npm test
npm run build
npm run lint
```

`npm test` runs the selected test suites listed in `frontend/package.json`, including context/progress, preview, editing, and downloading. Some other test files are empty scaffolding and are not evidence of coverage. `npm run build` checks TypeScript and builds the frontend. Building alone does not configure production hosting or the API proxy.

- **ModuleNotFoundError:** Install the missing dependency into the same Python environment used by `python -m uvicorn`. `nh3` is required at backend startup; `markdownify` is needed to export edited documents as Markdown.
- **Missing PDF/Word converter:** Verify WeasyPrint and its native libraries with `python -m weasyprint --info`, and install `pdf2docx` for Word output. The API reports converter availability errors without requiring another video upload.
- **Cannot resolve `vitest/config`:** Run `npm ci` in `frontend/`, including development dependencies. The Vite configuration imports Vitest's configuration helper.
- **Processing/API failure:** Read the backend terminal for details and the page's error feedback. Check FFmpeg, readable audio, network access, API credentials, and access to the models configured in `backend/transcribe.py`.

Job files are kept under `temp/jobs/<upload_id>/`; uploads are not automatically removed after download. The original HTML and selected images are in `output/`, while saved edits are stored separately as `edited_document.html`. Downloads use the edits without overwriting the original.

The application currently targets local use. Job progress is stored in server memory and resets when Uvicorn restarts. Browser workflow state also resets on a full page refresh. Polling stops after a failed status request. Transcription still uses shared `temp/segment_N.mp3` filenames, so simultaneous jobs are not fully isolated. Complete one video at a time until that behavior is changed.

## Developer Table of Contents:

The web frontend calls the REST API; it does not import or run Python directly. 

### `backend/main.py`

FastAPI entry point. Creates `app`, saves uploads into job folders, starts processing tasks, exposes document/keyframe operations, and sanitizes saved edits.

- `health_check()`: Returns the backend health response.
- `save_upload()`: Saves the uploaded video into a new UUID-named job folder and rejects empty files.
- `upload_video()` / `generate()`: Separate upload/audio-extraction and generation endpoints retained alongside the combined workflow.
- `generate_documentation()`: Accepts a video and context, responds with 202 Accepted, and schedules background processing.
- `run_documentation_job()` / `set_job_stage()` / `get_job_status()`: Run and report the processing stages.
- `find_document()` / `get_document()`: Locate and serve the document, preferring saved edits and inserting the base URL for image assets. Preview theme styling is added to the response without changing the saved document.
- `download_document()`: Selects the requested exporter and returns an attachment response.
- `get_document_asset()` / `get_keyframe_frame()`: Serve selected and candidate images.
- `get_keyframes()` / `extract_keyframes_route()` / `select_keyframe_route()` / `refine_keyframe_route()` / `finalize_keyframes_route()`: Expose the keyframe service through HTTP.
- `find_body()` / `save_document()`: Extract and sanitize edited HTML, keep the original page styling, and replace the separate edits file atomically. Saves are limited to 5,000,000 bytes.

The main browser workflow uses these endpoints:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Check whether the API responds. |
| POST | `/api/generate-documentation` | Upload `video` and `context` as multipart form data and start processing. |
| GET | `/api/jobs/{upload_id}` | Poll the processing stage and failure state. |
| GET | `/api/keyframes/{upload_id}` | Read intervals, candidate images, and selections. |
| POST | `/api/keyframes/{upload_id}/extract` | Find intervals and extract candidate frames. |
| POST | `/api/keyframes/{upload_id}/select` | Save a candidate using JSON fields `frame` and `image`. |
| POST | `/api/keyframes/{upload_id}/refine` | Extract candidates between two images using JSON fields `frame` and `images`. |
| POST | `/api/keyframes/{upload_id}/finalize` | Check that all required images have been selected. |
| GET | `/api/keyframes/{upload_id}/frames/{frame}/{filename}` | Serve a candidate image. |
| GET | `/api/documents/{upload_id}` | Return HTML for review/editing; accepts the `theme` query parameter. |
| PUT | `/api/documents/{upload_id}` | Save edited HTML sent as `text/html` and return the saved document. |
| GET | `/api/documents/{upload_id}/assets/{filename}` | Serve a selected image. |
| GET | `/api/documents/{upload_id}/download?format=html` | Download `html`, `markdown`, `pdf`, or `docx`. HTML and Markdown return ZIPs. |

### `backend/processVideo.py`

FFmpeg operations reused from the original pipeline.

- `transcode_audio()`: Extracts the video's audio into an MP3 file.
- `interval_frame_extraction()`: Extracts JPG candidates from requested time intervals at the requested frame rate.
- `preliminary_video_processing()`: Creates the job's processing directory and extracts audio.

### `backend/transcribe.py`

Backend-only OpenAI API communication. Loads the API key from the environment or `.env`.

- `transcribe()`: Splits audio into ten-minute segments, transcribes them with timestamps, and requests Markdown work instructions with image placeholders. Saves transcription and Markdown files.
- `obtain_time_intervals()`: Uses the transcript and HTML image descriptions to request time intervals for keyframe extraction, then saves the interval text file.
- `process_entry()` / `validate_interval()`: Nested helpers inside `obtain_time_intervals()` that parse and normalize returned intervals.

### `backend/generatePage.py`

Builds an HTML document from generated Markdown.

- `replace_image_placeholders()`: Numbers image placeholders consistently so HTML and Markdown exports reference the same `frame_N.jpg` files.
- `generate_page()`: Converts Markdown into the styled HTML page. The API supplies `output_dir`; the retained desktop path can still open a folder-selection dialog.

### `backend/keyframes.py`

Job-scoped keyframe extraction, selection, and refinement. Stores metadata in `keyframes.json` and uses per-job locks for these operations.

- `extract_keyframes()`: Finds intervals and extracts candidates, reusing valid cached results unless forced.
- `get_keyframe_state()`: Returns intervals, candidate URLs/timestamps, selections, and missing frames.
- `select_keyframe()`: Copies the selected candidate into `output/frame_N.jpg`.
- `refine_keyframe()`: Extracts nine candidates between two selected timestamps and clears that interval's old selection.
- `finalize_keyframes()`: Checks that extraction and all selections are complete, then returns document URLs.
- `resolve_frame_image()` / `resolve_document_asset()`: Validate and resolve paths for served images.
- `KeyframeError`: Service error translated into an HTTP response by `backend/main.py`.

### `backend/docExport.py`

Packages the document and referenced images for downloading. Saved edits take precedence over the original generated page.

- `_find_document()`: Reads the document to export and checks its referenced keyframes.
- `html_export()`: Builds an HTML-and-images ZIP in memory.
- `_edited_markdown()` / `markdown_export()`: Convert saved edits to Markdown when present and build a Markdown-and-images ZIP.
- `pdf_export()`: Renders HTML as PDF with image paths resolved relative to the job's output folder.
- `docx_export()`: Converts the PDF into Word format.
- `ExportUnavailableError`: Reports a missing converter dependency.

### `frontend/src/main.tsx`, `frontend/src/App.tsx`, and `frontend/src/layouts/Layout.tsx`

React startup, routes, and the shared header/footer. `App.tsx` wraps the routes in `AppStateProvider`. The header contains the theme toggle.

### `frontend/src/pages/`

- `homePage/HomePage.tsx`: Upload entry point and backend connection indicator.
- `contextPage/ContextPage.tsx`: Context entry, submission, progress display, and navigation to candidate extraction/selection.
- `imageSelectionPage/ImageSelectionPage.tsx`: Loads candidates, coordinates selection/refinement, and opens the editor after finalization.
- `documentEditingPage/DocumentEditingPage.tsx`: Guards and hosts the document editor.
- `previewPage/PreviewPage.tsx`: Read-only themed preview with navigation to editing and downloading.
- `resultPage/ResultPage.tsx`: Format selection, download preparation feedback, and errors.

### `frontend/src/features/`

- `videoUpload/components/dragAndDrop/DragAndDrop.tsx`: Browse/drop input, extension checks, file confirmation, and status placement.
- `contextModification/`: Default context, context-length validation, submission state, and the `submitContext()` service for multipart video/context requests.
- `progressStages/`: `useJobProgress()` polls every 1.5 seconds until completion/failure. Constants map backend stages to frontend milestone labels and percentages.
- `keyframeSelection/`: Candidate grid, multi-image refinement interaction, and Fetch services for keyframe endpoints.
- `documentEditing/`: `DocumentEditor` loads HTML into a sandboxed iframe, enables body editing, saves/discards changes, and handles retry/Finish. `getDocument()` and `saveDocument()` communicate with the API.
- `documentSaving/documentDownload.ts`: Defines the four formats and their descriptions. `downloadDocument()` fetches the export, reads the suggested filename, and starts a browser download using a Blob URL.

### `frontend/src/hooks/globalHook.ts` and `frontend/src/components/ui/`

- `AppStateProvider()` / `useAppState()`: Share the selected video, context, processing result, and theme for the current browser session.
- `Button/` and `Input/`: Shared UI controls.
- `BackendStatus/BackendStatus.tsx`: Checks `/api/health` on mount with a five-second timeout and displays a connection message/light.
- `ThemeToggle/ThemeToggle.tsx`: Changes the shared light/dark theme. Starts in light mode after a full page load; it does not read system preferences or save the selection in local storage.

### `frontend/vite.config.ts` and `frontend/package.json`

Vite/React configuration, local `/api` proxy, frontend dependencies, and npm scripts. Vitest uses the jsdom environment for the configured component/service/hook tests.

The former desktop driver and Tkinter interface are retained in `backend/backend.py` and `backend/legacyGUI.py` for reference and can be safely removed if so desired. They are not the entry points for the web application. Start the web application with Uvicorn and Vite as described above.
