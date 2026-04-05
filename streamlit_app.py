import streamlit as st
import os
import json
import tempfile
from extractor import FNOLExtractor
from router import FNOLLogic

# Page configuration
st.set_page_config(
    page_title="Autonomous Claim Agent",
    page_icon="🛡️",
    layout="wide"
)

# Initialize Backend Components
extractor = FNOLExtractor()
logic = FNOLLogic()

# Custom Styling - FIXED FOR DARK MODE VISIBILITY
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stAlert { border-radius: 10px; }
    .metric-card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        border: 1px solid #ddd;
        margin-bottom: 10px;
    }
    .metric-card h6 {
        color: #666 !important;
        margin-bottom: 5px;
        font-weight: bold;
    }
    .metric-card h4 {
        color: #333 !important;
        margin: 0;
        font-weight: 800;
    }
    </style>
""", unsafe_allow_html=True)

# App Header
st.title("🛡️ Autonomous FNOL Claims Agent")
st.markdown("### Intelligent Triage & Routing Dashboard")
st.divider()

# Sidebar for Sample Files
with st.sidebar:
    st.header("📋 Test Scenarios")
    st.info("Test the agent with 4 distinct cases to verify routing logic.")
    
    sample_files = {
        "1. Fast-Track (Minor Collision)": "sample_docs/fast_track_claim.pdf",
        "2. Specialist (Injury Claim)": "sample_docs/specialist_injury.pdf",
        "3. Investigation (Fraud Flag)": "sample_docs/investigation_required.pdf",
        "4. Blank Template (Rejection)": "sample_docs/blank_acord_form.pdf"
    }
    
    selected_sample = st.selectbox("Select a Scenario:", options=list(sample_files.keys()))
    
    # If button is clicked, we force the app to use the sample
    if st.button("Load & Process Scenario"):
        with open(sample_files[selected_sample], "rb") as f:
            st.session_state['sample_data'] = f.read()
            st.session_state['sample_filename'] = sample_files[selected_sample]
            st.session_state['use_sample'] = True

    if st.button("Clear Selections"):
        if 'use_sample' in st.session_state: del st.session_state['use_sample']
        if 'sample_data' in st.session_state: del st.session_state['sample_data']
        st.rerun()

# Main Area
uploaded_file = st.file_uploader("Upload an FNOL PDF Document", type=["pdf"])

# PRIORITY LOGIC: Use sample if button was clicked, otherwise use uploaded file
input_data = None
filename = "Unknown"

if st.session_state.get('use_sample') and not uploaded_file:
    input_data = st.session_state['sample_data']
    filename = st.session_state['sample_filename']
    st.success(f"📍 Currently previewing Sample: **{selected_sample}**")
elif uploaded_file:
    input_data = uploaded_file.read()
    filename = uploaded_file.name
    # Ensure sample mode is off if a new file is uploaded
    if 'use_sample' in st.session_state: st.session_state['use_sample'] = False
elif st.session_state.get('use_sample'):
    # This handles the case where a file is in the uploader but the user wants to see the sample
    input_data = st.session_state['sample_data']
    filename = st.session_state['sample_filename']
    st.warning("⚠️ Ignoring uploaded file to show Sample Scenario. Clear the uploader to go back to your file.")

# Processing Logic
if input_data:
    with st.spinner("Agent is analyzing the claim..."):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(input_data)
            tmp_path = tmp.name
        
        raw_text = extractor.extract_text_from_pdf(tmp_path)
        extracted = extractor.extract_fields(raw_text)
        missing = logic.detect_missing_fields(extracted)
        route = logic.determine_route(extracted, missing)
        confidence = logic.calculate_confidence(extracted, missing)
        reasoning = logic.get_reasoning(route, extracted, missing)
        
        total_fields = 16
        found_fields = sum(1 for v in extracted.values() if v is not None and v != "")
        os.unlink(tmp_path)

    # --- TOP METRICS BAR ---
    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        st.markdown(f'<div class="metric-card"><h6>FIELDS EXTRACTED</h6><h4>{found_fields} / {total_fields}</h4></div>', unsafe_allow_html=True)
    with mc2:
        st.markdown(f'<div class="metric-card"><h6>CONFIDENCE SCORE</h6><h4>{confidence}</h4></div>', unsafe_allow_html=True)
    with mc3:
        route_display_color = "#28a745" if route == "Fast-track" else "#ffc107" if route == "Manual Review" else "#dc3545" if route == "Investigation Flag" else "#17a2b8"
        st.markdown(f'<div class="metric-card"><h6>ROUTE</h6><h4 style="color:{route_display_color}">{route}</h4></div>', unsafe_allow_html=True)

    st.divider()

    # --- UI RESULTS ---
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.subheader("🤖 Reasoning & Triage")
        if route == "Form Request": st.error("**BLANK FORM DETECTED**")
        elif route == "Fast-track": st.success("**READY FOR FAST-TRACK**")
        elif route == "Specialist Queue": st.info("**SPECIALIST ASSIGNED**")
        elif route == "Investigation Flag": st.error("**POTENTIAL FRAUD FLAG**")
        else: st.warning("**MANUAL INTERVENTION REQUIRED**")
        st.write(reasoning)
        if missing and route != "Form Request":
            st.markdown("#### ⚠️ Missing Data")
            for field in missing: st.markdown(f"- :red[{field}]")

    with col2:
        st.subheader("📊 Structured Output")
        def truncate_dict(d):
            new_d = {}
            for k, v in d.items():
                if isinstance(v, str) and len(v) > 150: new_d[k] = v[:147] + "..."
                else: new_d[k] = v
            return new_d

        st.json({
            "status": "processed",
            "recommendedRoute": route,
            "confidence": confidence,
            "extractedFields": truncate_dict(extracted)
        })
else:
    st.info("Upload a PDF file or select a scenario from the sidebar to begin.")
