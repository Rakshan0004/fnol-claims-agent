# 🛠️ Technical Deep-Dive: FNOL Agent

This document provides a detailed technical overview of the implementation choices, internal data flows, and error handling strategies for the Autonomous Claim Agent.

---

## 🏗️ System Architecture & Data Flow

The agent operates in a synchronous, linear pipeline to ensure traceability:

1.  **Ingestion (PyMuPDF)**: 
    *   Reads the raw binary PDF.
    *   Extracts normalized UTF-8 text.
2.  **Extraction (Claude API / Mock)**:
    *   The raw text is injected into a **System Prompt**.
    *   Claude identifies entities and maps them to a JSON structure.
    *   **Decision**: We use 16 specific fields (Date of Loss, Policyholder, etc.) as they are the industry standard for FNOL.
3.  **Triage (Rule Engine)**:
    *   Takes the JSON output and runs it through `router.py`.
    *   Runs **Missing Field Analysis** to detect if critical data is absent.
    *   Runs **Keyword Analysis** for fraud/injury detection.
4.  **Validation (Pydantic)**:
    *   The `ProcessingResult` model enforces that all data types are correct before it reaches the UI.
5.  **Interface (FastAPI/Streamlit)**:
    *   The UI calls the internal classes to display results in real-time.

---

## 🔬 Design Choices & Rationale

### Choice 1: Rule-Based Routing vs. Pure ML
- **Why**: In insurance, "Explainable AI" (XAI) is critical. If a claim is denied or flagged for investigation, a human needs to know *exactly* why. 
- **Reality**: Pure ML models are often "black boxes." By using Python rules for routing, we ensure our logic is 100% transparent and easily adjustable by a business user.

### Choice 2: Pydantic v2 for Schema Enforcement
- **Why**: LLM outputs can be unpredictable. By using Pydantic, we guarantee that if the AI hallucinates a string where we expect a number (like for `Estimated Damage`), the system catches it immediately rather than crashing the frontend.

### Choice 3: The "Mock" Fallback Pattern
- **Why**: To ensure the project is immediately runnable by an evaluator without requiring them to pay for/setup an API key. This shows empathy for the end-user (the HR evaluator).

---

## ⚠️ Error Handling & Robustness

- **Blank Form Detection**: We implemented a label-density check. If a document contains high concentrations of form labels (e.g., "SECONDARY", "CELL") but no unique values, it's flagged as a blank template.
- **API Resilience**: The extraction class is built with a fallback mechanism. If the Claude API fails or the key is invalid, it switches to scenario-based keyword matching to maintain service availability.
- **Data Truncation**: To prevent UI breakage in the dashboard, any extremely long accident descriptions are truncated with a word-boundary-safe ellipsis.

---
**Technical Documentation for Navsheen Koul (HR Evaluation - Autonomous Claim Agent)**
