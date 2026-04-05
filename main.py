import os
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
from typing import Optional
import tempfile

from claim_models import ProcessingResult
from extractor import FNOLExtractor
from router import FNOLLogic

app = FastAPI(title="FNOL Claims Processing Agent")

extractor = FNOLExtractor()
logic = FNOLLogic()

class AnalyzeRequest(BaseModel):
    text: Optional[str] = None

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Autonomous FNOL Claims Processing Agent",
        "endpoints": ["/analyze (POST)", "/health (GET)", "/docs (GET)"]
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "model": "Claude-3-Haiku"}

@app.post("/analyze", response_model=ProcessingResult)
async def analyze_claim(
    text: Optional[str] = None,
    file: Optional[UploadFile] = File(None)
):
    """
    Analyzes an FNOL claim from text or a PDF file.
    """
    raw_text = ""
    if file:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name
        
        raw_text = extractor.extract_text_from_pdf(tmp_path)
        os.unlink(tmp_path)
    elif text:
        raw_text = text
    else:
        raise HTTPException(status_code=400, detail="Either text or a PDF file must be provided.")

    if not raw_text or len(raw_text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Extracted text is too short to analyze.")

    # Process claim through agent layers
    extracted = extractor.extract_fields(raw_text)
    missing = logic.detect_missing_fields(extracted)
    route = logic.determine_route(extracted, missing)
    confidence = logic.calculate_confidence(extracted, missing)
    reasoning = logic.get_reasoning(route, extracted, missing)

    return ProcessingResult(
        extractedFields=extracted,
        missingFields=missing,
        recommendedRoute=route,
        confidence=confidence,
        reasoning=reasoning
    )

if __name__ == "__main__":
    # Small test CLI if run directly
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", help="Path to FNOL PDF")
    parser.add_argument("--text", help="Raw FNOL text")
    args = parser.parse_args()

    if args.file:
        print(f"Analyzing PDF: {args.file}...")
        txt = extractor.extract_text_from_pdf(args.file)
        ext = extractor.extract_fields(txt)
        miss = logic.detect_missing_fields(ext)
        conf = logic.calculate_confidence(ext, miss)
        rt = logic.determine_route(ext, miss)
        rs = logic.get_reasoning(rt, ext, miss)
        print(f"Route: {rt}")
        print(f"Confidence: {conf}")
        print(f"Reasoning: {rs}")
    else:
        uvicorn.run(app, host="0.0.0.0", port=8000)
