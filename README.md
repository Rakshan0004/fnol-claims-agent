# 🛡️ Autonomous FNOL Claims Processing Agent (Lite Version)

An intelligent automation agent designed to ingest First Notice of Loss (FNOL) documents, extract structured data, and perform automated triage/routing for insurance claims.

---

## 🚀 Quick Start for Navsheen (Local Run)

### 1. Prerequisites
- Python 3.10 or higher installed.

### 2. Setup
Clone the repository and navigate to the project folder:
```powershell
cd fnol-agent
pip install -r requirements.txt
```

### 3. Running the Dashboard (Recommended for Demo)
To see the agent in action with a visual interface and sample scenarios:
```powershell
python -m streamlit run streamlit_app.py
```
*Wait for the browser to open at `http://localhost:8501`.*

### 4. Running the REST API (Optional)
To test the professional API surface:
```powershell
python -m uvicorn main:app --reload
```
*Access interactive API documentation at `http://127.0.0.1:8000/docs`.*

---

## 🧩 Problem Breakdown & Architecture

### The Challenge
Insurance FNOL (First Notice of Loss) documents are often "fuzzy" — they contain messy OCR text, blank form templates, and varying accident descriptions. Traditional regex-based extraction fails here.

### My Approach: The "Hybrid Agent"
I built a **Decoupled Architecture** that separates AI's strengths from Business Logic's requirements:
1.  **AI Layer (Extraction)**: Uses LLM (Claude-3) to handle the messy NLP work of finding fields within OCR text.
2.  **Rule Layer (Logic)**: Uses Pure Python for routing. In insurance, decisions must be auditable and transparent, not a "black box."
3.  **Validation Layer (Schema)**: Uses Pydantic to enforce data types, ensuring the UI/Database never receives corrupted data.

---

## 🛠️ Logic & Triage Decisions

The agent translates raw data into business decisions based on the following routing table:

| Decision | Trigger Condition | Business Justification |
| :--- | :--- | :--- |
| **Fast-track** | Complete data + Damage < $25k | High-volume, low-risk cases. Automated payout. |
| **Specialist Queue** | Keywords: "Injury", "Hospital", "Neck pain" | Complex liability. Requires human medical expertise. |
| **Investigation Flag** | Keywords: "Staged", "Fraud", "Suspicious" | Fraud detection. Protects company loss ratios. |
| **Manual Review** | Missing data OR High damage value | High-risk/Incomplete cases. Requires oversight. |
| **Form Request** | Blank ACORD template detected | Prevents processing of unfilled/noisy documents. |

---

## 🤖 AI Usage & Choices

### Why Claude-3?
Claude was chosen for its high accuracy in document extraction and its ability to distinguish between "form labels" and "user-filled data." 

### How I accelerated development with AI tools:
- **Prompt Engineering**: Created structured prompts that force the LLM to return only JSON, eliminating the need for expensive post-processing.
- **Agentic Logic**: The agent doesn't just extract; it generates a **Reasoning Block** to explain *why* it made a decision, fulfilling a requirement for AI explainability.

---

## 📂 Project Structure
- **`main.py`**: FastAPI entry point and CLI tool.
- **`streamlit_app.py`**: Interactive dashboard for demoing scenarios.
- **`extractor.py`**: Handles PyMuPDF ingestion and Claude API calls (includes a robust **Mock Mode** for demoing without an API key).
- **`router.py`**: The business rules engine for triage and reasoning.
- **`claim_models.py`**: Pydantic models for data validation.
- **`sample_docs/`**: 4 distinct PDF scenarios (Fast-track, Injury, Fraud, Blank Template).

---
**Submission by Rakshan Chintala** 
*Entry-level Developer | Focused on AI/Automation & Product Engineering*
