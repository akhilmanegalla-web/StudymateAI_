# AI StudyMate — Document Q&A + Learning Companion

Your AI-powered Document Learning Companion built as part of the Generative AI Internship at **DevNest.code**.

---

## 1. Project Overview

**AI StudyMate** is a modular Python + Streamlit application that combines the **Day 1 Technical Foundation** (environment setup, Google Gemini API connection test, and real PyMuPDF PDF extraction with 1-based page numbers) and the **Session 3 Frontend Milestone** (a complete 5-section SaaS-style Streamlit interface) into one unified workspace.

It is built exclusively with **native Streamlit components** — zero HTML, CSS, JavaScript, or external frontend frameworks.

## 2. Objective

Build a clean, secure, beginner-friendly, and professionally designed learning companion that helps students upload study PDFs, inspect extracted page-wise text, and explore Document Q&A, Summaries, Interactive Quizzes, and Learning Progress Analytics.

---

## 3. Feature Status Breakdown

### Fully Functional Features (Real Backend Logic)
- **Python Virtual Environment (`venv`)** and pinned direct dependencies in `requirements.txt`.
- **Secure Environment Variable Loading** using `python-dotenv` with `.env`, `.env.example`, and `.gitignore`.
- **Gemini API Connection Script (`test_ai.py`)** using the official `google-genai` SDK with error handling for missing keys, invalid credentials, unavailable models, rate limits, and network issues. *(Requires your real API key in `.env` to receive a live response.)*
- **Real PDF Upload & Validation** in the Streamlit sidebar (`.pdf` extension validation + `%PDF-` header check).
- **Real PDF Text Extraction (`pdf_processor.py`)** using PyMuPDF (`fitz`), processing uploaded bytes in memory.
- **Accurate 1-Based Page Number Preservation** returning `[{"page_number": 1, "text": "..."}, ...]`.
- **Robust PDF Edge-Case Handling** for empty pages, scanned/image-only PDFs (with OCR explanation), encrypted PDFs, and corrupted/invalid files.
- **Page-by-Page Text Inspector** allowing direct inspection of real extracted text per page inside the app.
- **Interactive Quiz Engine** with 5 MCQs, answer selection via radio buttons, validation for unanswered questions, score & percentage calculation, per-question feedback & explanations, duplicate-scoring prevention, and Retake Quiz reset.
- **Persistent Session State (`st.session_state`)** preserving uploaded PDF data, extracted pages, status, chat history, summary state, and quiz progress across tab switches.

### Features Using Demonstration / Dummy Data (Session 3 Frontend Milestone)
- **Chat Q&A Tab**: Displays a complete chat interface with starter prompts, source citation cards, and the required `"I could not find this information in your uploaded document."` fallback test. Responses are clearly labelled as demonstration previews — **no RAG or fake page citations are generated**.
- **Summary Tab**: Displays topic-wise summaries, important concepts, key points, and quick revision notes using clearly labelled sample placeholder content (paired with real PyMuPDF document stats).
- **Quiz Questions**: The interactive scoring engine is real, while the 5 MCQs themselves are predefined sample questions (clearly labelled as demonstration questions, not PDF-generated).
- **Learning Progress Dashboard**: Displays KPI metrics (`8` topics covered, `3` quiz attempts, `75%` latest score, `68%` average, `65%` progress, weak topic `OSI Model`), native charts, revision recommendations, and a topic progress table using sample placeholder data.

### Future Backend Features (Out of Scope for Day 1 + Session 3)
- Document chunking, embeddings, and vector search (ChromaDB / FAISS / RAG).
- Grounded Gemini Q&A answering strictly from the uploaded PDF with verified page citations.
- Real Gemini-powered PDF summarization.
- Real Gemini-powered PDF-to-MCQ quiz generation.
- Persistent SQLite database storage for quiz history and learning analytics.
- OCR pipeline (e.g., Tesseract) for scanned or handwritten PDFs.

---

## 4. Technology Stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.13+ |
| Frontend UI | Streamlit (native components only) |
| AI Provider | Google Gemini API |
| AI SDK | `google-genai` |
| PDF Extraction | PyMuPDF (`fitz`) |
| Environment Config | `python-dotenv` |
| Data / Charts | `pandas` (with Streamlit-native charts) |
| Version Control | Git & GitHub |

---

## 5. Folder Structure

```text
AI-StudyMate/
├── app.py                  # Main Streamlit application & sidebar PDF uploader
├── test_ai.py              # Standalone Google Gemini API connection test script
├── pdf_processor.py        # PyMuPDF in-memory text extraction module
├── requirements.txt        # Direct Python dependencies
├── .env                    # Local API key (IGNORED by Git — never commit!)
├── .env.example            # Safe template for environment variables
├── .gitignore              # Prevents committing venv, .env, cache, and DB files
├── README.md               # Project documentation
├── REVIEW_NOTES.md         # 25 mentor review questions & beginner-friendly answers
├── .streamlit/
│   └── config.toml         # Native Streamlit theme (Navy, White, Soft Blue)
├── components/
│   ├── __init__.py
│   ├── chat.py             # Chat Q&A tab (UI preview + citation layout)
│   ├── summary.py          # Summary tab (structured demo notes + real PDF stats)
│   ├── quiz.py             # Interactive MCQ quiz tab (working scoring + explanations)
│   └── dashboard.py        # Learning Progress Dashboard (metrics + native charts)
└── assets/                 # Reserved for future project assets
```

---

## 6. Installation & Virtual Environment Setup (Windows)

```powershell
# 1. Open terminal inside the project folder
cd path\to\studymateai

# 2. Create virtual environment named venv
python -m venv venv

# 3. Activate the virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt
```

---

## 7. API Key Configuration

1. Obtain a free Gemini API key from **Google AI Studio**: https://aistudio.google.com/
2. Copy `.env.example` to `.env` (if `.env` does not already exist).
3. Open `.env` and replace the placeholder value:

```env
GEMINI_API_KEY=your_real_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

> **Note on `GEMINI_MODEL`:** You can override the model name in `.env` at any time if a newer Flash model is recommended in Google AI Studio.

---

## 8. Running & Testing

### Test the Gemini API Connection (Day 1)

```powershell
venv\Scripts\activate
python test_ai.py
```

The script sends `"Explain Artificial Intelligence in simple words."` to Gemini using the official `google-genai` SDK and prints the response. If your key is missing, invalid, or the model is unavailable, it prints a helpful error message without exposing credentials.

### Launch the Streamlit Application (Day 1 + Session 3)

```powershell
venv\Scripts\activate
streamlit run app.py
```

Then open the local URL printed in your terminal (usually `http://localhost:8501`).

---

## 9. How PDF Processing Works (`pdf_processor.py`)

1. The sidebar accepts only `.pdf` files via `st.file_uploader`.
2. When you click **Process Document**, raw PDF bytes are passed to `process_pdf_bytes()`.
3. PyMuPDF (`fitz.open(stream=..., filetype="pdf")`) reads the PDF **in memory** — no temporary files are saved to disk.
4. Every page is extracted in sequence with 1-based page numbers:
   ```python
   [
       {"page_number": 1, "text": "Content from page 1"},
       {"page_number": 2, "text": "Content from page 2"},
   ]
   ```
5. The document handle is always closed in a `finally` block.
6. Empty pages are preserved with empty strings so page numbers remain accurate.
7. If a PDF has zero extractable text across all pages, AI StudyMate flags `needs_ocr = True` and explains that OCR is needed for scanned or image-based PDFs.

---

## 10. Current Limitations

- Chat Q&A, Summary, Quiz questions, and Progress Dashboard analytics currently use **demonstration data**.
- Scanned or handwritten PDFs cannot be read directly by PyMuPDF without OCR.
- Password-protected PDFs must be unlocked before uploading.
- Learning progress is stored temporarily in `st.session_state` and resets when the browser session restarts (until SQLite is added).

---

## 11. Security Instructions

- **Never** hardcode API keys inside `.py` files.
- **Never** print or screenshot your `.env` file contents.
- **Never** commit `.env` or `venv/` to GitHub.
- Always check `git status` before committing and pushing.
- If a key is ever accidentally exposed, revoke/rotate it immediately in Google AI Studio.

---

## 12. Internship Submission Summary

- **Project:** AI StudyMate
- **Organisation:** DevNest.code
- **Developer:** Akhil Manegalla
- **Milestone:** Day 1 Technical Foundation + Session 3 Full Streamlit Frontend
