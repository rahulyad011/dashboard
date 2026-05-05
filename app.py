"""
DocuGen Studio - Documentation Generation & Review Platform
Restructured with YAML config, modular backend, and quality scoring
"""
import streamlit as st
import pandas as pd
from datetime import datetime
from backend import (
    trigger_documentation_generation,
    get_generated_documentation_sessions,
    get_unified_documentation_view,
    get_cline_prompt_standards,
    save_cline_prompt_standards,
    check_existing_documentation,
    get_review_comments,
    save_review_comments,
    ensure_directories,
    DEFAULT_DOC_TYPES,
    analyze_document_quality,
    get_session_quality_summary,
    generate_ai_recommendations
)
from utils.config_loader import get_config
import json
import os
import tempfile
import shutil
import zipfile

# Page configuration
st.set_page_config(
    page_title="DocuGen Studio",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load configuration
config = get_config()
default_landing = config.get('app.default_landing_page', 'unified_view')
enable_progressive = config.get('app.enable_progressive_disclosure', True)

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
    .rating-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
        margin-left: 0.5rem;
    }
    .rating-excellent { background-color: #28a745; color: white; }
    .rating-good { background-color: #ffc107; color: #000; }
    .rating-fair { background-color: #fd7e14; color: white; }
    .rating-poor { background-color: #dc3545; color: white; }
    .rating-incomplete { background-color: #6c757d; color: white; }
    .doc-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
    }
    .score-bar {
        height: 8px;
        background-color: #e9ecef;
        border-radius: 4px;
        overflow: hidden;
        margin: 0.5rem 0;
    }
    .score-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        transition: width 0.3s ease;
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
    .stButton>button:disabled {
        background: #cccccc !important;
        color: #666666 !important;
        cursor: not-allowed !important;
        opacity: 0.6;
        transform: none !important;
        box-shadow: none !important;
    }
    .stButton>button:disabled:hover {
        transform: none !important;
        box-shadow: none !important;
    }
    .info-box {
        background: #f8f9fa;
        border: 2px solid #17a2b8;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        color: #333;
    }
    .empty-state {
        text-align: center;
        padding: 4rem 2rem;
        color: #6c757d;
    }
    .empty-state-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
    }
    /* Reduce markdown font sizes in expanders */
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] {
        font-size: 0.9rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h1 {
        font-size: 1.6rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h2 {
        font-size: 1.4rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h3 {
        font-size: 1.2rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h4 {
        font-size: 1.1rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h5,
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] h6 {
        font-size: 1rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] p {
        font-size: 0.9rem !important;
        line-height: 1.5 !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] code {
        font-size: 0.85rem !important;
    }
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] ul,
    .streamlit-expanderContent div[data-testid="stMarkdownContainer"] ol {
        font-size: 0.9rem !important;
    }
    .comment-mandatory {
        border-left: 4px solid #dc3545;
        background-color: #fff5f5;
        padding: 0.75rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    .comment-important {
        border-left: 4px solid #ffc107;
        background-color: #fffbf0;
        padding: 0.75rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)


def get_rating_badge_html(rating: str, icon: str) -> str:
    """Get HTML for rating badge"""
    rating_class = f"rating-{rating}"
    return f'<span class="rating-badge {rating_class}">{icon} {rating.title()}</span>'


def render_empty_state():
    """Render empty state when no documentation exists"""
    empty_config = config.get('ui.empty_state', {})
    title = empty_config.get('title', 'No Documentation Generated Yet')
    message = empty_config.get('message', 'Start by generating documentation in Stage 1.')
    button_text = empty_config.get('button_text', 'Go to Stage 1')
    
    st.markdown(f"""
    <div class="empty-state">
        <div class="empty-state-icon">📚</div>
        <h2>{title}</h2>
        <p>{message}</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button(f"🚀 {button_text}", type="primary", use_container_width=True):
            st.session_state['active_tab'] = 'stage1'
            st.rerun()


def render_stage1_documentation_generation():
    """Render Stage 1: Codebase upload and documentation generation"""
    st.markdown("### 📁 Stage 1: Documentation Generation")
    
    st.markdown("""
    <div class="info-box">
        <strong>How it works:</strong><br>
        1. Upload your codebase folder<br>
        2. System checks for existing documentation<br>
        3. Generate documentation using LLM (OpenAI, Gemini, or OCI GenAI)<br>
        4. View generated documentation files with quality ratings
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
    use_git_diff = False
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
                help="If checked, generate documentation only for files changed since last commit"
            )
    
    # Documentation type selection
    st.markdown("---")
    st.markdown("#### 📝 Select Documentation Types to Generate")
    
    doc_types = st.multiselect(
        "Choose which documentation files to generate:",
        options=DEFAULT_DOC_TYPES,
        default=DEFAULT_DOC_TYPES,
        help="Select the types of documentation you want to generate"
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
                        with tempfile.TemporaryDirectory() as temp_dir:
                            temp_path = os.path.join(temp_dir, uploaded_folder.name)
                            with open(temp_path, "wb") as f:
                                f.write(uploaded_folder.getbuffer())
                            
                            # Extract if zip
                            if uploaded_folder.name.endswith('.zip'):
                                extract_path = os.path.join(temp_dir, "extracted")
                                os.makedirs(extract_path, exist_ok=True)
                                with zipfile.ZipFile(temp_path, 'r') as zip_ref:
                                    zip_ref.extractall(extract_path)
                                codebase_path = extract_path
                            else:
                                codebase_path = temp_path
                    
                    # Trigger documentation generation
                    result = trigger_documentation_generation(
                        codebase_path=codebase_path,
                        doc_types=doc_types if doc_types else DEFAULT_DOC_TYPES,
                        use_git_diff=use_git_diff
                    )
                    
                    if result["status"] == "success":
                        st.session_state["last_generation"] = result
                        st.session_state["last_codebase_path"] = codebase_path
                        st.success(f"✅ Documentation generated successfully!")
                        st.balloons()
                        # Auto-switch to unified view
                        st.session_state['active_tab'] = 'unified_view'
                        st.rerun()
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


def render_unified_view():
    """Render Unified View: Simple documentation viewing (concise/detailed/original)"""
    st.markdown("### 📊 Unified Documentation View")
    
    # Get all documentation sessions
    sessions = get_generated_documentation_sessions()
    
    if not sessions:
        if enable_progressive:
            render_empty_state()
            return
        else:
            st.warning("⚠️ No documentation sessions found. Please generate documentation in Stage 1 first.")
            return
    
    # Auto-select latest session if available
    if "selected_session_id" not in st.session_state:
        st.session_state["selected_session_id"] = sessions[0]["session_id"] if sessions else None
    
    # Session selection
    st.markdown("#### 📂 Select Documentation Session")
    session_options = {f"{s['session_id']} ({s['file_count']} files)": s for s in sessions}
    selected_session_key = st.selectbox(
        "Choose a documentation generation session:",
        options=list(session_options.keys()),
        index=0 if sessions else None,
        help="Select a session to view its generated documentation files",
        key="unified_session_selector"
    )
    
    selected_session = session_options[selected_session_key]
    st.session_state["selected_session_id"] = selected_session["session_id"]
    
    if not selected_session.get("files"):
        st.warning("No files found in this session")
        return
    
    # File selection (simplified - no quality filtering)
    st.markdown("---")
    st.markdown("#### 📄 Select Documentation Files")
    
    selected_files = []
    file_info_map = {}
    
    for file_info in selected_session["files"]:
        file_key = f"unified_file_{selected_session['session_id']}_{file_info['filename']}"
        file_info_map[file_key] = file_info
        
        is_selected = st.checkbox(
            f"📄 {file_info['filename']} ({file_info['type']}) - {file_info['size']} bytes",
            key=file_key
        )
        
        if is_selected:
            selected_files.append(file_info['path'])
    
    # View mode selection (concise/detailed/original)
    st.markdown("---")
    st.markdown("#### 👁️ View Mode")
    view_mode = st.radio(
        "Choose how to display the documentation:",
        options=["concise", "detailed", "original"],
        format_func=lambda x: {
            "concise": "📋 Concise View",
            "detailed": "📖 Detailed View", 
            "original": "📄 Original File"
        }.get(x, x),
        help="Concise: summaries | Detailed: full content | Original: raw markdown file",
        key="unified_view_mode_selector"
    )
    
    # Generate/Update unified view button
    st.markdown("---")
    has_unified_view = "unified_view" in st.session_state
    button_text = "🔄 Update View" if has_unified_view else "🔍 Generate View"
    
    if not selected_files:
        st.info("ℹ️ **Please select at least one documentation file above before generating the view.**")
    
    if st.button(
        button_text, 
        type="primary", 
        use_container_width=True,
        disabled=not selected_files
    ):
        if selected_files:
            with st.spinner("Generating view..." if not has_unified_view else "Updating view..."):
                if view_mode == "original":
                    # For original mode, just store file paths
                    unified_view = {
                        "file_count": len(selected_files),
                        "total_size": sum(os.path.getsize(f) for f in selected_files if os.path.exists(f)),
                        "generated_at": datetime.now().isoformat(),
                        "view_mode": "original",
                        "files": selected_files
                    }
                else:
                    unified_view = get_unified_documentation_view(selected_files, view_mode=view_mode)
                
                st.session_state["unified_view"] = unified_view
                st.session_state["unified_view_mode"] = view_mode
                st.success("✅ View generated!")
                st.rerun()
    
    # Display unified view
    if "unified_view" in st.session_state:
        st.markdown("---")
        st.markdown("#### 📚 Documentation View")
        
        unified = st.session_state["unified_view"]
        current_mode = st.session_state.get("unified_view_mode", unified.get("view_mode", "detailed"))
        
        # Summary stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Files Included", unified["file_count"])
        with col2:
            st.metric("Total Size", f"{unified.get('total_size', 0):,} bytes")
        with col3:
            st.metric("View Mode", current_mode.title())
        
        # Display content based on mode
        if current_mode == "original":
            # Show original files with smaller fonts
            for filepath in unified.get("files", []):
                if os.path.exists(filepath):
                    filename = os.path.basename(filepath)
                    with st.expander(f"📄 {filename}", expanded=True):
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                        # Use smaller font styling
                        st.markdown(f'<div class="markdown-text">{content}</div>', unsafe_allow_html=True)
        else:
            # Show unified view sections with smaller fonts
            for section in unified.get("sections", []):
                expander_label = f"📄 {section['type'].upper()}: {section['filename']}"
                with st.expander(expander_label, expanded=True):
                    if "summary" in section:
                        # Concise view (CSS handles font sizing)
                        st.markdown(section["summary"])
                        st.caption(f"Size: {section['size']} bytes")
                    elif "content" in section:
                        # Detailed view (CSS handles font sizing)
                        st.markdown(section["content"])
                        st.caption(f"Size: {section['size']} bytes | Lines: {section.get('line_count', 'N/A')}")


def render_quality_details(analysis: dict, compact: bool = False):
    """Render quality analysis details"""
    rating = analysis.get('rating', 'unknown')
    scores = analysis.get('scores', {})
    breakdown = analysis.get('breakdown', {})
    recommendations = analysis.get('recommendations', [])
    
    if not compact:
        st.markdown(f"**Overall Rating:** {analysis.get('rating_icon', '⚪')} {rating.title()}")
        st.markdown(f"**Overall Score:** {analysis.get('overall_score', 0):.1%}")
    
    # Sub-component scores
    st.markdown("**Sub-Component Scores:**")
    
    score_items = [
        ('Completeness', scores.get('completeness', 0), breakdown.get('completeness', {}).get('details', {})),
        ('Quality', scores.get('quality', 0), breakdown.get('quality', {}).get('details', {})),
        ('Accuracy', scores.get('accuracy', 0), breakdown.get('accuracy', {}).get('details', {})),
        ('Usability', scores.get('usability', 0), breakdown.get('usability', {}).get('details', {}))
    ]
    
    for name, score, details in score_items:
        col1, col2 = st.columns([2, 3])
        with col1:
            st.markdown(f"**{name}:** {score:.1%}")
        with col2:
            st.progress(score)
        
        # Show details in expander
        if details and not compact:
            with st.expander(f"View {name} Details"):
                st.json(details)
    
    # Recommendations
    if recommendations:
        st.markdown("**Recommendations:**")
        for rec in recommendations:
            st.info(f"💡 {rec}")


def render_review_page():
    """Render Review Page: Quality scoring, AI recommendations, and review comments"""
    st.markdown("### 🔍 Review & Quality Assessment")
    
    # Get all documentation sessions
    sessions = get_generated_documentation_sessions()
    
    if not sessions:
        st.warning("⚠️ No documentation sessions found. Please generate documentation in Stage 1 first.")
        return
    
    # Session selection
    if "review_session_id" not in st.session_state:
        st.session_state["review_session_id"] = sessions[0]["session_id"] if sessions else None
    
    st.markdown("#### 📂 Select Documentation Session")
    session_options = {f"{s['session_id']} ({s['file_count']} files)": s for s in sessions}
    selected_session_key = st.selectbox(
        "Choose a documentation session to review:",
        options=list(session_options.keys()),
        index=0 if sessions else None,
        help="Select a session to review its documentation quality",
        key="review_session_selector"
    )
    
    selected_session = session_options[selected_session_key]
    session_id = selected_session["session_id"]
    st.session_state["review_session_id"] = session_id
    
    if not selected_session.get("files"):
        st.warning("No files found in this session")
        return
    
    # Get quality analysis for all files
    codebase_path = st.session_state.get("last_codebase_path")
    file_analyses = {}
    all_recommendations = []
    
    st.markdown("---")
    st.markdown("#### 📊 Quality Analysis & Scoring")
    
    for file_info in selected_session["files"]:
        analysis = analyze_document_quality(
            file_info['path'],
            file_info['type'],
            codebase_path
        )
        file_analyses[file_info['path']] = analysis
        
        # Generate AI recommendations
        recommendations = generate_ai_recommendations(analysis, file_info['type'], file_info['path'])
        for rec in recommendations:
            rec['doc_type'] = file_info['type']
            rec['doc_filename'] = file_info['filename']
            all_recommendations.append(rec)
    
    # Display quality details for each document
    for file_info in selected_session["files"]:
        analysis = file_analyses[file_info['path']]
        rating_html = get_rating_badge_html(analysis['rating'], analysis['rating_icon'])
        
        with st.expander(f"📄 {file_info['filename']}", expanded=False):
            # Display rating badge inside expander
            st.markdown(rating_html, unsafe_allow_html=True)
            st.markdown("---")
            render_quality_details(analysis, compact=False)
    
    # AI Recommendations Section
    st.markdown("---")
    st.markdown("#### 🤖 AI-Generated Review Recommendations")
    st.info("Select recommendations you want to include in your review comments. You can also add custom comments below.")
    
    # Get existing review comments
    review_data = get_review_comments(session_id)
    selected_recs = review_data.get("selected_recommendations", [])
    
    # Display recommendations with checkboxes
    selected_recommendations = []
    
    if not all_recommendations:
        st.info("ℹ️ No AI recommendations generated. All documents meet quality standards.")
    else:
        for idx, rec in enumerate(all_recommendations):
            priority_icon = "🔴" if rec.get('priority') == 'mandatory' else "🟡"
            priority_label = "Mandatory" if rec.get('priority') == 'mandatory' else "Important"
            
            rec_id = f"rec_{session_id}_{idx}"
            # Use plain text in checkbox label (no markdown)
            checkbox_label = f"{priority_icon} [{priority_label}] {rec['text']}"
            is_selected = st.checkbox(
                checkbox_label,
                value=rec_id in selected_recs,
                key=rec_id
            )
            
            if is_selected:
                selected_recommendations.append({
                    **rec,
                    'rec_id': rec_id
                })
    
    # Additional Comments Section
    st.markdown("---")
    st.markdown("#### 💬 Additional Review Comments")
    
    additional_comments = review_data.get("additional_comments", [])
    
    # Add new comment
    with st.expander("➕ Add New Comment", expanded=False):
        new_comment_text = st.text_area(
            "Comment:",
            placeholder="Enter your review comment here...",
            key="new_comment_text"
        )
        new_comment_priority = st.radio(
            "Priority:",
            options=["mandatory", "important"],
            format_func=lambda x: "🔴 Mandatory" if x == "mandatory" else "🟡 Important",
            key="new_comment_priority"
        )
        
        if st.button("Add Comment", key="add_comment_btn"):
            if new_comment_text.strip():
                additional_comments.append({
                    "text": new_comment_text.strip(),
                    "priority": new_comment_priority,
                    "source": "user",
                    "added_at": datetime.now().isoformat()
                })
                review_data["additional_comments"] = additional_comments
                save_review_comments(session_id, review_data)
                st.success("✅ Comment added!")
                st.rerun()
    
    # Display existing additional comments
    if additional_comments:
        st.markdown("**Your Comments:**")
        for idx, comment in enumerate(additional_comments):
            priority_class = "comment-mandatory" if comment.get('priority') == 'mandatory' else "comment-important"
            priority_icon = "🔴" if comment.get('priority') == 'mandatory' else "🟡"
            comment_text = comment["text"].replace('<', '&lt;').replace('>', '&gt;')
            st.markdown(f'<div class="{priority_class}">{priority_icon} <strong>[{comment.get("priority", "important").title()}]</strong> {comment_text}</div>', unsafe_allow_html=True)
            
            # Delete button
            if st.button("🗑️ Delete", key=f"delete_comment_{idx}"):
                additional_comments.pop(idx)
                review_data["additional_comments"] = additional_comments
                save_review_comments(session_id, review_data)
                st.rerun()
    
    # Reviewer's Comments Summary
    st.markdown("---")
    st.markdown("#### 📝 Reviewer's Comments Summary")
    
    # Combine selected recommendations and additional comments
    all_review_comments = []
    
    # Add selected recommendations
    for rec in selected_recommendations:
        all_review_comments.append({
            "text": rec['text'],
            "priority": rec.get('priority', 'important'),
            "source": "ai",
            "doc_type": rec.get('doc_type', ''),
            "category": rec.get('category', 'general')
        })
    
    # Add additional comments
    for comment in additional_comments:
        all_review_comments.append(comment)
    
    # Display all comments
    if all_review_comments:
        mandatory_count = sum(1 for c in all_review_comments if c.get('priority') == 'mandatory')
        important_count = sum(1 for c in all_review_comments if c.get('priority') == 'important')
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Mandatory Comments", mandatory_count)
        with col2:
            st.metric("Important Comments", important_count)
        
        st.markdown("**All Review Comments:**")
        for comment in all_review_comments:
            priority_class = "comment-mandatory" if comment.get('priority') == 'mandatory' else "comment-important"
            priority_icon = "🔴" if comment.get('priority') == 'mandatory' else "🟡"
            source_badge = "🤖 AI" if comment.get('source') == 'ai' else "👤 User"
            comment_text = comment["text"].replace('<', '&lt;').replace('>', '&gt;')
            st.markdown(f'<div class="{priority_class}">{priority_icon} <strong>[{comment.get("priority", "important").title()}]</strong> {source_badge} {comment_text}</div>', unsafe_allow_html=True)
    else:
        st.info("No review comments added yet. Select recommendations above or add custom comments.")
    
    # Save selected recommendations
    if st.button("💾 Save Review Comments", key="save_review_comments"):
        review_data["selected_recommendations"] = [rec['rec_id'] for rec in selected_recommendations]
        review_data["additional_comments"] = additional_comments
        save_review_comments(session_id, review_data)
        st.success("✅ Review comments saved!")
        st.rerun()
    
    # Approval Section
    st.markdown("---")
    st.markdown("#### ✅ Review Approval")
    
    # Check if there are mandatory comments
    has_mandatory = any(c.get('priority') == 'mandatory' for c in all_review_comments)
    
    if has_mandatory:
        st.warning("⚠️ **Cannot approve review:** There are mandatory comments that must be resolved first.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Approve Review", type="primary", use_container_width=True, disabled=has_mandatory):
            review_data["status"] = "approved"
            review_data["approved_at"] = datetime.now().isoformat()
            review_data["approved_by"] = "Reviewer"  # Could be from user session
            save_review_comments(session_id, review_data)
            st.success("✅ Review approved!")
            st.balloons()
            st.rerun()
    
    with col2:
        if st.button("🔄 Move to Development", use_container_width=True):
            review_data["status"] = "in_development"
            save_review_comments(session_id, review_data)
            st.success("✅ Review moved to development stage!")
            st.rerun()
    
    # Show current status
    current_status = review_data.get("status", "pending")
    status_colors = {
        "approved": "🟢",
        "in_development": "🟡",
        "rejected": "🔴",
        "pending": "⚪"
    }
    st.info(f"**Current Status:** {status_colors.get(current_status, '⚪')} {current_status.title()}")


def render_standards():
    """Render Standards Page: Manager can edit cline prompt standards and rules"""
    st.markdown("### ⚙️ Prompt Standards & Rules")
    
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
            
            # Quality summary
            codebase_path = st.session_state.get("last_codebase_path")
            quality_summary = get_session_quality_summary(latest_session["files"], codebase_path)
            st.markdown("---")
            st.markdown("### 📊 Quality Metrics")
            st.metric("Overall Rating", quality_summary['overall_rating'].title())
            st.metric("Average Score", f"{quality_summary['overall_score']:.1%}")
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.info("""
        This dashboard helps you:
        1. Generate documentation using LLM
        2. Review and unify documentation
        3. Manage prompt standards
        """)
    
    # Determine active tab based on default landing page and progressive disclosure
    if "active_tab" not in st.session_state:
        if default_landing == "unified_view" and sessions:
            st.session_state["active_tab"] = "unified_view"
        else:
            st.session_state["active_tab"] = "stage1"
    
    # Main tabs for different stages
    tab1, tab2, tab3, tab4 = st.tabs([
        "📁 Stage 1: Generate Docs",
        "📊 Unified View",
        "🔍 Review",
        "⚙️ Standards"
    ])
    
    # Render based on active tab preference
    if st.session_state.get("active_tab") == "unified_view":
        with tab2:
            render_unified_view()
        with tab1:
            render_stage1_documentation_generation()
        with tab3:
            render_review_page()
        with tab4:
            render_standards()
    else:
        with tab1:
            render_stage1_documentation_generation()
        with tab2:
            render_unified_view()
        with tab3:
            render_review_page()
        with tab4:
            render_standards()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 2rem;'>"
        f"DocuGen Studio {config.get('app.version', '2.0')} | LLM-powered documentation"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    ensure_directories()
    main()
