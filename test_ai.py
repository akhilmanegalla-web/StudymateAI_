"""
Gemini API Connection Test Script for AI StudyMate (Day 1 Task).

Usage:
    python test_ai.py

Requirements:
    - A valid GEMINI_API_KEY stored inside your local `.env` file.
    - Optional GEMINI_MODEL variable in `.env` (defaults to gemini-2.5-flash).
"""

import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors

# Prompt required for the Day 1 API verification test.
TEST_PROMPT = "Explain Artificial Intelligence in simple words."

# Default Gemini model (can be overridden in .env via GEMINI_MODEL).
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# Placeholder values that should be treated as "key not configured yet".
PLACEHOLDER_KEYS = {
    "",
    "your_actual_api_key_here",
    "your_gemini_api_key_here",
    "YOUR_API_KEY",
}


def load_gemini_config() -> tuple[str | None, str]:
    """Load GEMINI_API_KEY and GEMINI_MODEL securely from the `.env` file."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    if api_key in PLACEHOLDER_KEYS:
        return None, model_name

    return api_key, model_name


def test_gemini_connection() -> int:
    """
    Initialize the Gemini client, send the test prompt, and print the response.

    Returns:
        0 if a real AI response was received successfully, 1 otherwise.
    """
    print("=" * 60)
    print("AI StudyMate - Gemini API Connection Test")
    print("=" * 60)

    api_key, model_name = load_gemini_config()

    if not api_key:
        print("\n[ERROR] GEMINI_API_KEY is missing or still set to a placeholder.")
        print("\nHow to fix this:")
        print("  1. Get a free API key from Google AI Studio: https://aistudio.google.com/")
        print("  2. Open your local `.env` file (never commit it to GitHub).")
        print("  3. Set: GEMINI_API_KEY=your_real_key")
        print("  4. Run again: python test_ai.py")
        return 1

    print(f"Model  : {model_name}")
    print(f"Prompt : {TEST_PROMPT}")
    print("\nSending request to Google Gemini API...\n")

    try:
        # Initialize the official google-genai client with the key from `.env`.
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model_name,
            contents=TEST_PROMPT,
        )

        response_text = (response.text or "").strip()
        if not response_text:
            print("[WARNING] Connected to Gemini, but received an empty response.")
            return 1

        print("-" * 60)
        print("Gemini Response:")
        print("-" * 60)
        print(response_text)
        print("-" * 60)
        print("\n[SUCCESS] Real response received from Google Gemini API.")
        return 0

    except genai_errors.APIError as exc:
        status_code = getattr(exc, "code", None)
        print(f"[ERROR] Gemini API error (status code: {status_code}).")

        if status_code in (401, 403):
            print(
                "Cause: Invalid or unauthorized API key. "
                "Verify GEMINI_API_KEY in your `.env` file."
            )
        elif status_code == 404:
            print(
                f"Cause: Model '{model_name}' was not found or is unavailable for your key. "
                "Try updating GEMINI_MODEL in `.env` (for example, to a current Flash model "
                "listed in Google AI Studio)."
            )
        elif status_code == 429:
            print(
                "Cause: Rate limit or quota exceeded. "
                "Please wait a moment and try again."
            )
        else:
            print(f"Details: {getattr(exc, 'message', str(exc))}")
        return 1

    except (ConnectionError, TimeoutError, OSError) as exc:
        print("[ERROR] Network error while connecting to Google Gemini API.")
        print("Check your internet connection, firewall, or proxy settings.")
        print(f"Details: {exc}")
        return 1

    except Exception as exc:
        err_msg = str(exc)
        if any(
            hint in err_msg.lower()
            for hint in ("getaddrinfo", "connection", "timed out", "network")
        ):
            print("[ERROR] Network error while connecting to Google Gemini API.")
            print("Check your internet connection, firewall, or proxy settings.")
            print(f"Details: {err_msg}")
        else:
            print(f"[ERROR] Unexpected error while calling Gemini API: {err_msg}")
        return 1


if __name__ == "__main__":
    sys.exit(test_gemini_connection())
