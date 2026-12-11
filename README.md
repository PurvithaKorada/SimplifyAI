# SimplifyAI

An AI-powered course content simplification dashboard using Streamlit and IBM watsonx.ai (IBM Granite).

## Features

- Upload a PDF directly from your computer or paste notes.
- Simplify material for Beginner, Intermediate, and Advanced learners.
- Generate structured summaries.
- Ask questions grounded in the supplied notes.
- Generate Easy, Medium, and Hard MCQ quizzes.
- Create a personalized learning guide.
- Download generated results as a text file.

## Requirements

- Python 3.10 or newer
- An IBM Cloud API key
- A watsonx.ai project ID with access to the selected Granite model

## Setup on Windows

1. Open this folder in VS Code.
2. Open **Terminal > New Terminal**.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Copy `.env.example` to a new file named `.env`.
6. Open `.env` and add your own IBM Cloud API key and watsonx.ai Project ID.
   - Do not put quotation marks around the values.
   - Do not share the `.env` file or commit it to GitHub.

7. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit will open the dashboard in your browser.

## IBM configuration

The default settings are:

- URL: `https://eu-de.ml.cloud.ibm.com`
- Model ID: `ibm/granite-4-h-small`

If your project uses a different region or model, update `.env` accordingly.

## PDF notes

The app extracts selectable text from PDFs using PyPDF. Scanned/image-only PDFs may not contain extractable text and will need OCR before they can be processed.

## Security

Keep your IBM API key in `.env`. The `.gitignore` file excludes `.env` from Git. Never paste your key into source code, screenshots, chat messages, or a public repository.

## Important

The app sends the extracted study text to IBM watsonx.ai for model processing. Avoid uploading confidential or personal documents unless you are authorized to do so. Always review AI-generated study material for accuracy.
