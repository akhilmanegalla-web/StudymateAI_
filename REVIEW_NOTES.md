# AI StudyMate — Mentor Review Notes (25 Q&As)

Beginner-friendly questions and answers to help you confidently explain every part of **AI StudyMate** during your **DevNest.code** internship review.

---

## Python & Virtual Environments

### 1. What is a Python virtual environment (`venv`) and why do we use it?
A virtual environment is an isolated folder that stores its own copy of Python packages for a single project. It prevents version conflicts between different projects (for example, one project needing an older Streamlit version while another needs a newer one).

### 2. What is the purpose of `requirements.txt`?
`requirements.txt` lists all direct Python packages needed to run the project. Anyone (or a mentor) can recreate the exact environment using one command: `pip install -r requirements.txt`.

### 3. Why should we NOT push the `venv/` folder to GitHub?
The `venv/` folder is very large (hundreds of megabytes) and contains machine-specific binaries. Instead, we upload `requirements.txt` and ignore `venv/` in `.gitignore`.

### 4. Why did we split the project into `app.py`, `pdf_processor.py`, and `components/`?
This is called **modular architecture** (separation of concerns). Putting PDF logic in `pdf_processor.py` and each UI tab in `components/` makes the code easier to read, test, debug, and upgrade later when we connect RAG or SQLite.

### 5. What does `try ... except ... finally` do in `pdf_processor.py`?
- `try` runs the code that opens and reads the PDF.
- `except` catches errors (like corrupted PDFs) and turns them into clear, friendly messages instead of crashing the app.
- `finally` always runs `document.close()`, freeing memory even if an error occurred.

---

## APIs, Google Gemini & `google-genai`

### 6. What is an API?
API stands for **Application Programming Interface**. It works like a waiter in a restaurant: your Python script sends a request (a prompt) to Google's servers, and the API brings back the response (the AI-generated text).

### 7. What is the Google Gemini API?
Google Gemini is a family of generative AI models hosted by Google. Through the Gemini API, our Python application can send prompts and receive intelligent text responses without needing to train or host an AI model locally.

### 8. Which SDK did we use to connect to Gemini, and why?
We used the official **`google-genai`** SDK (`from google import genai`). It is Google's current, recommended Python SDK for Gemini API calls using `genai.Client(api_key=...)` and `client.models.generate_content(...)`.

### 9. Why did we make the Gemini model name configurable via `GEMINI_MODEL`?
AI providers regularly release newer models and retire older ones. Reading `GEMINI_MODEL` from `.env` lets us switch models easily without editing Python code.

### 10. What kinds of errors does `test_ai.py` handle?
1. Missing or placeholder `GEMINI_API_KEY`.
2. Invalid or unauthorized API key (HTTP 401/403).
3. Unavailable or misspelled model name (HTTP 404).
4. Rate limit / quota exceeded (HTTP 429).
5. Network or connection failures (`ConnectionError`, `TimeoutError`, `OSError`).
6. Empty response or unexpected runtime errors.

---

## API Security & `.env`

### 11. What is a `.env` file and how does `python-dotenv` work?
A `.env` file stores secret configuration values like `GEMINI_API_KEY=...` as simple key-value pairs on your local computer. Calling `load_dotenv()` loads those values into environment variables so `os.getenv("GEMINI_API_KEY")` can read them safely.

### 12. Why should we NEVER hardcode an API key directly in Python code?
If you hardcode a key and push the code to GitHub, anyone can copy it, abuse your quota, or run up charges. Keeping secrets in `.env` (and ignoring `.env` via `.gitignore`) prevents credential leaks.

### 13. What is the difference between `.env` and `.env.example`?
- `.env` contains your **real secret API key** and is **ignored by Git**.
- `.env.example` contains **safe placeholder text only** and **IS committed to GitHub** so teammates or mentors know which variables to configure.

### 14. What should you do if you accidentally push an API key to GitHub?
Immediately **revoke/delete** that key in Google AI Studio and generate a new one. Simply deleting the line in a later commit is not enough because Git keeps commit history.

---

## PyMuPDF (`fitz`) & PDF Processing

### 15. What is PyMuPDF and why do we write `import fitz`?
PyMuPDF is a fast, accurate Python library for reading PDFs and extracting text. It is installed using `pip install PyMuPDF`, and its Python import name is `fitz` (named after the underlying MuPDF rendering library, Fitz).

### 16. Why do we open the PDF from bytes in memory instead of saving it to disk?
`fitz.open(stream=bytes(pdf_bytes), filetype="pdf")` reads the uploaded file directly from RAM. This is faster, cleaner, safer (no leftover temporary files on disk), and works smoothly with Streamlit's `st.file_uploader`.

### 17. How do we preserve accurate page numbers starting from 1?
Python loops are 0-indexed (`0, 1, 2, ...`), so for every page index we store `"page_number": index + 1`. That matches the real page numbers a student sees in a PDF viewer.

### 18. Why do we keep empty pages in the extracted list instead of skipping them?
Skipping blank or image-only pages would shift all later page numbers or make page counts misleading. Keeping them with `"text": ""` preserves exact 1-to-1 page accuracy and lets us report which pages had no extractable text.

### 19. What happens if a user uploads a scanned PDF (only images)?
PyMuPDF extracts **embedded text**, not text trapped inside images. If no page has text, `pdf_processor.py` sets `needs_ocr = True` and displays a clear warning explaining that **OCR (Optical Character Recognition)** is needed to read scanned pages.

### 20. How does the app reject non-PDF or fake PDF files?
It validates in three layers:
1. `st.file_uploader(..., type=["pdf"])` restricts file selection in the UI.
2. `app.py` checks that the filename ends with `.pdf`.
3. `pdf_processor.py` checks for the standard `%PDF-` file header and handles PyMuPDF parsing errors cleanly.

---

## Streamlit & Session State

### 21. Why does Streamlit rerun the whole Python script when you click a button?
That is Streamlit's execution model: every user interaction triggers a fresh top-to-bottom rerun so the UI always reflects the latest data.

### 22. What is `st.session_state` and why is it essential in AI StudyMate?
Because Streamlit reruns the script on every click, ordinary Python variables would reset every time. `st.session_state` acts like a per-user dictionary that persists across reruns and tab switches — keeping the uploaded PDF, extracted pages, chat history, summary flag, and quiz score intact.

### 23. How does the Quiz prevent duplicate scoring?
When you click **Submit Quiz**, the app sets `st.session_state["quiz_submitted"] = True`, stores the calculated score, and disables both the radio buttons and the **Submit Quiz** button. Only clicking **Retake Quiz** resets the state for a new attempt.

### 24. How did we style AI StudyMate professionally without HTML, CSS, or JavaScript?
We combined:
- Streamlit's native theme file (`.streamlit/config.toml`) for the Navy Blue, White, and Soft Blue palette.
- Native layout widgets: `st.container(border=True)`, `st.columns()`, `st.tabs()`, `st.metric()`, `st.progress()`, `st.expander()`, `st.status()`, `st.chat_message()`, `st.bar_chart()`, `st.line_chart()`, and `st.dataframe()` with `ProgressColumn`.

---

## Git & GitHub

### 25. What is the difference between Git and GitHub, and what is `.gitignore`?
- **Git** is the version-control tool installed on your computer that tracks file changes and commits.
- **GitHub** is the cloud platform where you host your Git repository online to back up and share code.
- **`.gitignore`** is a text file listing files and folders (like `venv/`, `.env`, `__pycache__/`, `*.db`) that Git should ignore and never upload.
