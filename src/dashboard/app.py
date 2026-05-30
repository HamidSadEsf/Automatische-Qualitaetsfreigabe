"""Streamlit dashboard for automated quality release of batch records."""

import streamlit as st
import logging
from typing import Optional
from ..models.batch_record import BatchRecord
from ..extraction.openai_extractor import extract_batch_data
from ..rules_engine.compliance_checker import check_batch_compliance
from ..config.gmp_limits import COMPLIANCE_COLORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Quality Release Dashboard",
        page_icon="✅",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Title and description
    st.title("🌿 Medical Cannabis Quality Release")
    st.markdown("""
    Automated quality release system for batch records using AI-powered PDF extraction
    and deterministic GMP compliance checking.
    """)

    # Initialize session state
    if 'batch_record' not in st.session_state:
        st.session_state.batch_record = None
    if 'compliance_report' not in st.session_state:
        st.session_state.compliance_report = None
    if 'approval_status' not in st.session_state:
        st.session_state.approval_status = None

    # Sidebar for file upload
    with st.sidebar:
        st.header("Upload Batch Record")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            help="Upload the production batch record PDF"
        )

        if uploaded_file:
            process_pdf(uploaded_file)

    # Main content area
    if st.session_state.batch_record:
        display_results()
    else:
        st.info("📄 Please upload a batch record PDF to begin the quality release process.")

def process_pdf(uploaded_file):
    """Process the uploaded PDF file."""
    try:
        with st.spinner("🔍 Extracting data from PDF..."):
            # Save the uploaded file temporarily
            temp_path = f"temp_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            # Extract batch data
            batch_record = extract_batch_data(temp_path)

            if batch_record:
                st.session_state.batch_record = batch_record
                st.success("✅ Data extracted successfully!")

                # Check compliance
                with st.spinner("🔬 Checking compliance against GMP limits..."):
                    compliance_report = check_batch_compliance(batch_record)
                    st.session_state.compliance_report = compliance_report

                    if compliance_report['overall_compliant']:
                        st.success("✅ All parameters within GMP limits!")
                    else:
                        st.warning("⚠️ Some parameters outside GMP limits")
            else:
                st.error("❌ Failed to extract data from PDF")

    except Exception as e:
        st.error(f"❌ Error processing PDF: {str(e)}")
        logger.error(f"Error processing PDF: {str(e)}")

def display_results():
    """Display the extracted data and compliance results."""
    batch_record = st.session_state.batch_record
    compliance_report = st.session_state.compliance_report

    # Batch information header
    st.header(f"Batch Record: {batch_record.batch_id}")
    st.markdown("---")

    # Display extracted parameters
    st.subheader("📊 Extracted Parameters")
    cols = st.columns(2)

    for idx, (param, description) in enumerate(compliance_report['parameters'].items()):
        with cols[idx % 2]:
            param_data = compliance_report['parameters'][param]
            value = param_data['value']
            compliant = param_data['compliant']

            # Color code based on compliance
            color = COMPLIANCE_COLORS['compliant'] if compliant else COMPLIANCE_COLORS['non_compliant']

            st.markdown(f"**{description}**")
            st.markdown(f"<span style='color: {color}; font-size: 24px; font-weight: bold;'>{value:.1f}</span>",
                        unsafe_allow_html=True)

            # Show limits
            st.caption(f"GMP Limits: {param_data['min_limit']:.1f} - {param_data['max_limit']:.1f}")

            # Compliance indicator
            if compliant:
                st.markdown("✅ Compliant", help="Within GMP limits")
            else:
                st.markdown("❌ Non-Compliant", help="Outside GMP limits")

    st.markdown("---")

    # Compliance summary
    st.subheader("📋 Compliance Summary")
    cols = st.columns([1, 3])

    with cols[0]:
        if compliance_report['overall_compliant']:
            st.markdown("<div style='background-color: #4CAF50; color: white; padding: 20px; border-radius: 10px; text-align: center;'>"
                        "✅ COMPLIANT</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='background-color: #F44336; color: white; padding: 20px; border-radius: 10px; text-align: center;'>"
                        "❌ NON-COMPLIANT</div>", unsafe_allow_html=True)

    with cols[1]:
        st.markdown("### Compliance Details")
        for param, param_data in compliance_report['parameters'].items():
            status_icon = "✅" if param_data['compliant'] else "❌"
            st.markdown(f"{status_icon} **{param.replace('_', ' ').title()}**: "
                       f"{param_data['value']:.1f} ({param_data['min_limit']:.1f}-{param_data['max_limit']:.1f})")

    # Warnings section
    if compliance_report['warnings']:
        st.subheader("⚠️ Warnings")
        for warning in compliance_report['warnings']:
            st.markdown(f"- **{warning['parameter'].replace('_', ' ').title()}**: "
                       f"{warning['value']:.1f} is outside the range {warning['limit']}")

    st.markdown("---")

    # Human-in-the-loop approval
    st.subheader("👤 Human Approval")
    st.markdown("""
    Before finalizing the quality release, a qualified person must review and approve the results.
    """)

    if st.session_state.approval_status:
        if st.session_state.approval_status == 'approved':
            st.success("✅ Batch has been approved for release")
        else:
            st.error("❌ Batch was rejected")
    else:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("👍 Approve Batch", type="primary", use_container_width=True):
                st.session_state.approval_status = 'approved'
                st.rerun()
        with col2:
            if st.button("👎 Reject Batch", type="secondary", use_container_width=True):
                st.session_state.approval_status = 'rejected'
                st.rerun()

    # Operator notes and signature
    if batch_record.operator_notes:
        st.subheader("📝 Operator Notes")
        st.text_area("Notes", batch_record.operator_notes, height=100, disabled=True)

    if batch_record.signature:
        st.subheader("🖋️ Operator Signature")
        st.text_area("Signature", batch_record.signature, height=50, disabled=True)

if __name__ == "__main__":
    main()