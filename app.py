import streamlit as st
import pandas as pd
from datetime import datetime
from backend import (
    trigger_cline_documentation_generation,
    get_generated_documentation_sessions,
    get_unified_documentation_view,
    get_cline_prompt_standards,
    save_cline_prompt_standards,
    save_codebase_upload,
    check_existing_documentation,
    get_review_comments,
    save_review_comments,
    ensure_directories,
    DEFAULT_DOC_TYPES
)
import json
import os
import tempfile
import shutil

# Page configuration
st.set_page_config(
    page_title="Documentation Review Dashboard",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for attractive UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
    }
    .stage-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
    .stage-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    .stage-title {
        font-size: 1.5rem;
        font-weight: bold;
    }
    .doc-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    .success-box {
        background: #d4edda;
        border: 2px solid #28a745;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background: #f8f9fa;
        border: 2px solid #17a2b8;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        color: #333;
    }
    .info-box strong {
        color: #17a2b8;
        font-size: 1.1rem;
    }
    .info-box br {
        line-height: 1.8;
    }
    </style>
""", unsafe_allow_html=True)

def render_stage1_documentation_generation():
    """Render Stage 1: Codebase upload and documentation generation"""
    st.markdown("### 📁 Stage 1: Documentation Generation")
    
    st.markdown("""
    <div class="info-box">
        <strong>How it works:</strong><br>
        1. Upload your codebase folder<br>
        2. System checks for existing documentation<br>
        3. Trigger cline to generate documentation (readme, codeflow, etc.)<br>
        4. View generated documentation files
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader for codebase folder
    st.markdown("#### 📤 Upload Codebase")
    uploaded_folder = st.file_uploader(
        "Select codebase folder (or zip file)",
        type=['zip', 'tar', 'gz'],
        help="Upload your codebase as a zip file. The system will extract and analyze it."
    )
    
    # Alternative: Directory path input (for local development)
    st.markdown("---")
    st.markdown("#### 🔗 Or Provide Codebase Path")
    codebase_path = st.text_input(
        "Local codebase path (optional)",
        help="If running locally, you can provide a direct path to the codebase folder",
        placeholder="/path/to/your/codebase"
    )
    
    # Check existing documentation
    if codebase_path and os.path.exists(codebase_path):
        doc_info = check_existing_documentation(codebase_path)
        
        col1, col2 = st.columns(2)
        with col1:
            if doc_info["has_documentation"]:
                st.success(f"✅ Documentation exists (last updated: {doc_info.get('last_updated', 'Unknown')})")
            else:
                st.info("ℹ️ No existing documentation found")
        
        with col2:
            use_git_diff = st.checkbox(
                "Generate docs only for recent changes (git diff)",
                value=doc_info.get("should_use_git_diff", False),
                help="If checked, cline will generate documentation only for files changed since last commit"
            )
    
    # Documentation type selection
    st.markdown("---")
    st.markdown("#### 📝 Select Documentation Types to Generate")
    
    doc_types = st.multiselect(
        "Choose which documentation files to generate:",
        options=DEFAULT_DOC_TYPES,
        default=DEFAULT_DOC_TYPES,
        help="Select the types of documentation you want cline to generate"
    )
    
    # Generate button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        generate_btn = st.button("🚀 Generate Documentation", type="primary", use_container_width=True)
    
    with col2:
        if st.button("🔄 Check Status", use_container_width=True):
            st.rerun()
    
    # Handle generation
    if generate_btn:
        if not codebase_path and not uploaded_folder:
            st.error("❌ Please upload a codebase folder or provide a codebase path")
        else:
            with st.spinner("🔄 Generating documentation... This may take a few moments."):
                try:
                    # Handle uploaded file
                    if uploaded_folder:
                        # Save uploaded file temporarily
                        with tempfile.TemporaryDirectory() as temp_dir:
                            temp_path = os.path.join(temp_dir, uploaded_folder.name)
                            with open(temp_path, "wb") as f:
                                f.write(uploaded_folder.getbuffer())
                            
                            # Extract if zip
                            if uploaded_folder.name.endswith('.zip'):
                                import zipfile
                                extract_path = os.path.join(temp_dir, "extracted")
                                os.makedirs(extract_path, exist_ok=True)
                                with zipfile.ZipFile(temp_path, 'r') as zip_ref:
                                    zip_ref.extractall(extract_path)
                                codebase_path = extract_path
                            else:
                                codebase_path = temp_path
                    
                    # Trigger cline (placeholder)
                    result = trigger_cline_documentation_generation(
                        codebase_path=codebase_path,
                        doc_types=doc_types if doc_types else DEFAULT_DOC_TYPES,
                        use_git_diff=use_git_diff if 'use_git_diff' in locals() else False
                    )
                    
                    if result["status"] == "success":
                        st.session_state["last_generation"] = result
                        st.success(f"✅ Documentation generated successfully!")
                        st.json(result)
                    else:
                        st.error(f"❌ Error: {result.get('message', 'Unknown error')}")
                
                except Exception as e:
                    st.error(f"❌ Error generating documentation: {str(e)}")
    
    # Show last generation result
    if "last_generation" in st.session_state:
        st.markdown("---")
        st.markdown("#### 📋 Generated Documentation Files")
        
        generation = st.session_state["last_generation"]
        files = generation.get("files", {})
        
        for doc_type, file_info in files.items():
            with st.expander(f"📄 {doc_type.upper()}: {file_info['filename']}", expanded=False):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**Path:** `{file_info['path']}`")
                    st.markdown(f"**Size:** {file_info['size']} bytes")
                    st.markdown(f"**Generated:** {file_info['generated_at']}")
                
                with col2:
                    if os.path.exists(file_info['path']):
                        with open(file_info['path'], 'r', encoding='utf-8') as f:
                            content = f.read()
                        st.download_button(
                            "📥 Download",
                            content,
                            file_name=file_info['filename'],
                            mime="text/markdown",
                            key=f"download_{doc_type}"
                        )
                
                # Preview content
                if os.path.exists(file_info['path']):
                    with open(file_info['path'], 'r', encoding='utf-8') as f:
                        preview = f.read()
                    st.markdown("**Preview:**")
                    st.markdown(preview[:500] + "..." if len(preview) > 500 else preview)

def render_stage2_unified_view():
    """Render Stage 2: Documentation selection and unified view"""
    st.markdown("### 📊 Stage 2: Unified Documentation View")
    
    st.markdown("""
    <div class="info-box">
        <strong>How it works:</strong><br>
        1. Select documentation files from previous generations<br>
        2. Choose view mode: Concise or Detailed<br>
        3. View unified overview of all selected documentation<br>
        4. Review comments and suggestions
    </div>
    """, unsafe_allow_html=True)
    
    # Get all documentation sessions
    sessions = get_generated_documentation_sessions()
    
    if not sessions:
        st.warning("⚠️ No documentation sessions found. Please generate documentation in Stage 1 first.")
        return
    
    # Session selection
    st.markdown("#### 📂 Select Documentation Session")
    session_options = {f"{s['session_id']} ({s['file_count']} files)": s for s in sessions}
    selected_session_key = st.selectbox(
        "Choose a documentation generation session:",
        options=list(session_options.keys()),
        help="Select a session to view its generated documentation files"
    )
    
    selected_session = session_options[selected_session_key]
    
    # File selection
    st.markdown("---")
    st.markdown("#### 📄 Select Documentation Files")
    
    if not selected_session.get("files"):
        st.warning("No files found in this session")
        return
    
    # Create checkboxes for each file
    selected_files = []
    file_options = {}
    
    for file_info in selected_session["files"]:
        file_key = f"file_{selected_session['session_id']}_{file_info['filename']}"
        file_options[file_key] = file_info
        
        # Use checkbox value directly - Streamlit manages the state automatically
        is_selected = st.checkbox(
            f"📄 {file_info['filename']} ({file_info['type']}) - {file_info['size']} bytes",
            key=file_key
        )
        
        if is_selected:
            selected_files.append(file_info['path'])
    
    # View mode selection
    st.markdown("---")
    st.markdown("#### 👁️ View Mode")
    view_mode = st.radio(
        "Choose how to display the unified view:",
        options=["concise", "detailed"],
        format_func=lambda x: "📋 Concise View" if x == "concise" else "📖 Detailed View",
        help="Concise view shows summaries, detailed view shows full content"
    )
    
    # Generate unified view
    if selected_files:
        st.markdown("---")
        if st.button("🔍 Generate Unified View", type="primary"):
            with st.spinner("Generating unified view..."):
                unified_view = get_unified_documentation_view(selected_files, view_mode=view_mode)
                st.session_state["unified_view"] = unified_view
                st.success("✅ Unified view generated!")
    
    # Display unified view
    if "unified_view" in st.session_state:
        st.markdown("---")
        st.markdown("#### 📚 Unified Documentation Overview")
        
        unified = st.session_state["unified_view"]
        
        # Summary stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Files Included", unified["file_count"])
        with col2:
            st.metric("Total Size", f"{unified['total_size']:,} bytes")
        with col3:
            st.metric("View Mode", view_mode.title())
        
        # Display sections
        for section in unified["sections"]:
            with st.expander(f"📄 {section['type'].upper()}: {section['filename']}", expanded=True):
                if view_mode == "concise":
                    st.markdown("**Summary:**")
                    st.markdown(section["summary"])
                    st.caption(f"Size: {section['size']} bytes")
                else:
                    st.markdown("**Full Content:**")
                    st.markdown(section["content"])
                    st.caption(f"Size: {section['size']} bytes | Lines: {section.get('line_count', 'N/A')}")
        
        # Download unified view
        st.markdown("---")
        unified_markdown = f"# Unified Documentation View\n\n"
        unified_markdown += f"Generated: {unified['generated_at']}\n"
        unified_markdown += f"Files: {unified['file_count']}\n\n"
        
        for section in unified["sections"]:
            unified_markdown += f"## {section['type'].upper()}: {section['filename']}\n\n"
            if view_mode == "concise":
                unified_markdown += section["summary"] + "\n\n"
            else:
                unified_markdown += section["content"] + "\n\n"
        
        st.download_button(
            "📥 Download Unified View",
            unified_markdown,
            file_name=f"unified_docs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown"
        )

def render_review_stage():
    """Render Review Stage: Manager can edit cline prompt standards and rules"""
    st.markdown("### ⚙️ Review Stage: Cline Prompt Standards & Rules")
    
    st.markdown("""
    <div class="info-box">
        <strong>How it works:</strong><br>
        1. Review current cline prompt standards and rules<br>
        2. Edit prompts for different documentation types<br>
        3. Update rules and settings<br>
        4. Save changes to be used in future documentation generation
    </div>
    """, unsafe_allow_html=True)
    
    # Get current standards
    standards = get_cline_prompt_standards()
    
    st.markdown("---")
    st.markdown("#### 📋 Current Standards")
    
    # Display current version and last updated
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Version", standards.get("version", "1.0"))
    with col2:
        last_updated = standards.get("last_updated", "Unknown")
        st.metric("Last Updated", datetime.fromisoformat(last_updated).strftime("%Y-%m-%d %H:%M") if "T" in last_updated else last_updated)
    
    # Rules section
    st.markdown("---")
    st.markdown("#### 📜 General Rules")
    
    rules = standards.get("rules", [])
    new_rules = st.text_area(
        "Rules (one per line):",
        value="\n".join(rules),
        height=150,
        help="Enter rules that cline should follow when generating documentation"
    )
    
    # Prompts section
    st.markdown("---")
    st.markdown("#### 💬 Documentation Type Prompts")
    
    prompts = standards.get("prompts", {})
    edited_prompts = {}
    
    for doc_type in DEFAULT_DOC_TYPES:
        st.markdown(f"**{doc_type.upper()}**")
        edited_prompts[doc_type] = st.text_area(
            f"Prompt for {doc_type}:",
            value=prompts.get(doc_type, ""),
            height=100,
            key=f"prompt_{doc_type}",
            help=f"Custom prompt for generating {doc_type} documentation"
        )
    
    # Settings section
    st.markdown("---")
    st.markdown("#### ⚙️ Settings")
    
    settings = standards.get("settings", {})
    
    col1, col2 = st.columns(2)
    with col1:
        include_code_examples = st.checkbox(
            "Include Code Examples",
            value=settings.get("include_code_examples", True),
            help="Whether to include code examples in generated documentation"
        )
        include_diagrams = st.checkbox(
            "Include Diagrams",
            value=settings.get("include_diagrams", True),
            help="Whether to include diagrams in generated documentation"
        )
    
    with col2:
        detail_level = st.selectbox(
            "Detail Level",
            options=["basic", "standard", "comprehensive"],
            index=["basic", "standard", "comprehensive"].index(settings.get("detail_level", "comprehensive")),
            help="Level of detail in generated documentation"
        )
        language = st.selectbox(
            "Language",
            options=["en", "es", "fr", "de", "zh"],
            index=["en", "es", "fr", "de", "zh"].index(settings.get("language", "en")),
            help="Language for generated documentation"
        )
    
    # Save button
    st.markdown("---")
    if st.button("💾 Save Standards & Rules", type="primary", use_container_width=True):
        updated_standards = {
            "version": standards.get("version", "1.0"),
            "rules": [r.strip() for r in new_rules.split("\n") if r.strip()],
            "prompts": edited_prompts,
            "settings": {
                "include_code_examples": include_code_examples,
                "include_diagrams": include_diagrams,
                "detail_level": detail_level,
                "language": language
            }
        }
        
        save_cline_prompt_standards(updated_standards)
        st.success("✅ Standards and rules saved successfully!")
        st.rerun()
    
    # Preview current standards as JSON
    st.markdown("---")
    with st.expander("🔍 View Standards as JSON"):
        st.json(standards)

def main():
    # Header
    st.markdown('<div class="main-header">📚 DocuGen Studio</div>', unsafe_allow_html=True)
    st.caption("Documentation Generation & Review Platform")
    
    # Sidebar
    with st.sidebar:
        st.header("📚 Navigation")
        
        # Quick stats
        st.markdown("### 📊 Quick Stats")
        sessions = get_generated_documentation_sessions()
        total_sessions = len(sessions)
        total_files = sum(s["file_count"] for s in sessions)
        
        st.metric("Total Sessions", total_sessions)
        st.metric("Total Files", total_files)
        
        if sessions:
            latest_session = sessions[0]
            st.metric("Latest Session", latest_session["session_id"])
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.info("""
        This dashboard helps you:
        1. Generate documentation using cline
        2. Review and unify documentation
        3. Manage cline prompt standards
        """)
    
    # Main tabs for different stages
    tab1, tab2, tab3 = st.tabs([
        "📁 Stage 1: Generate Docs",
        "📊 Stage 2: Unified View",
        "⚙️ Review: Standards"
    ])
    
    with tab1:
        render_stage1_documentation_generation()
    
    with tab2:
        render_stage2_unified_view()
    
    with tab3:
        render_review_stage()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 2rem;'>"
        "DocuGen Studio v2.0 | Cline integration placeholder"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    ensure_directories()
    main()
