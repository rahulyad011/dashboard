import streamlit as st
import pandas as pd
from datetime import datetime
from backend import (
    get_review_versions,
    get_component_scores,
    save_mandatory_recommendations,
    get_latest_review_version,
    get_all_versions_for_comparison
)
import json
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Manager Review Dashboard",
    page_icon="📊",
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
    .version-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        color: white;
    }
    .version-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    .version-title {
        font-size: 1.5rem;
        font-weight: bold;
    }
    .overall-score {
        font-size: 2rem;
        font-weight: bold;
        background: rgba(255, 255, 255, 0.2);
        padding: 0.5rem 1rem;
        border-radius: 10px;
    }
    .component-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
    }
    .component-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    .component-name {
        font-size: 1.2rem;
        font-weight: bold;
        color: #333;
    }
    .score-badge {
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .score-excellent {
        background: #10b981;
        color: white;
    }
    .score-good {
        background: #3b82f6;
        color: white;
    }
    .score-fair {
        background: #f59e0b;
        color: white;
    }
    .score-poor {
        background: #ef4444;
        color: white;
    }
    .metric-row {
        display: flex;
        gap: 1rem;
        margin: 0.5rem 0;
        padding: 0.5rem;
        background: #f8f9fa;
        border-radius: 5px;
    }
    .metric-label {
        font-weight: 600;
        color: #555;
        min-width: 150px;
    }
    .metric-value {
        color: #333;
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
    .recommendation-box {
        background: #fff3cd;
        border: 2px solid #ffc107;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .mandatory-badge {
        background: #dc3545;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.85rem;
        font-weight: bold;
        margin-left: 0.5rem;
    }
    .progress-container {
        background: #f0f0f0;
        border-radius: 10px;
        padding: 0.5rem;
        margin: 0.5rem 0;
    }
    .progress-bar {
        height: 25px;
        border-radius: 10px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: bold;
        transition: width 0.3s ease;
    }
    .stat-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        text-align: center;
        border-top: 4px solid #667eea;
    }
    </style>
""", unsafe_allow_html=True)

def get_score_class(score):
    """Return CSS class based on score value"""
    if score >= 90:
        return "score-excellent"
    elif score >= 75:
        return "score-good"
    elif score >= 60:
        return "score-fair"
    else:
        return "score-poor"

def format_score(score):
    """Format score with appropriate emoji"""
    if score >= 90:
        return f"⭐ {score}%"
    elif score >= 75:
        return f"✅ {score}%"
    elif score >= 60:
        return f"⚠️ {score}%"
    else:
        return f"❌ {score}%"

def render_component_scores(version_id, component_name, scores, version_history):
    """Render component scores with history and comment section"""
    st.markdown(f"### {component_name}")
    
    # Current version score with progress bar
    current_score = scores.get('current', 0)
    score_class = get_score_class(current_score)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown(f"**Current Score:** <span class='{score_class}' style='padding: 0.5rem 1rem; border-radius: 20px; display: inline-block;'>{format_score(current_score)}</span>", unsafe_allow_html=True)
        # Progress bar
        st.progress(current_score / 100)
    with col2:
        if st.button("📊 View History", key=f"history_{version_id}_{component_name}", use_container_width=True):
            st.session_state[f"show_history_{version_id}_{component_name}"] = not st.session_state.get(f"show_history_{version_id}_{component_name}", False)
    with col3:
        if st.button("📈 Chart View", key=f"chart_{version_id}_{component_name}", use_container_width=True):
            st.session_state[f"show_chart_{version_id}_{component_name}"] = not st.session_state.get(f"show_chart_{version_id}_{component_name}", False)
    
    # Show chart if expanded
    if st.session_state.get(f"show_chart_{version_id}_{component_name}", False):
        st.markdown("#### 📈 Score Trend")
        if version_history:
            history_df = pd.DataFrame(version_history)
            if 'Score' in history_df.columns:
                fig = px.line(
                    history_df, 
                    x='Version', 
                    y='Score',
                    markers=True,
                    title=f"{component_name} Score Trend",
                    color_discrete_sequence=['#667eea']
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    height=300
                )
                st.plotly_chart(fig, width='stretch', key=f"trend_chart_{version_id}_{component_name}")
        else:
            st.info("No chart data available")
    
    # Show history if expanded
    if st.session_state.get(f"show_history_{version_id}_{component_name}", False):
        st.markdown("#### 📈 Version History")
        if version_history:
            history_df = pd.DataFrame(version_history)
            st.dataframe(history_df, width='stretch', hide_index=True)
        else:
            st.info("No previous versions available")
    
    # Component details with visual metrics
    with st.expander(f"📋 {component_name} Details", expanded=False):
        # Create a radar chart for component breakdown
        if all(key in scores for key in ['code_quality', 'test_coverage', 'documentation', 'logging', 'security', 'qa_remarks']):
            categories = ['Code Quality', 'Test Coverage', 'Documentation', 'Logging', 'Security', 'QA Remarks']
            values = [
                scores.get('code_quality', 0),
                scores.get('test_coverage', 0),
                scores.get('documentation', 0),
                scores.get('logging', 0),
                scores.get('security', 0),
                scores.get('qa_remarks', 0)
            ]
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=component_name,
                line_color='#667eea'
            ))
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )),
                showlegend=True,
                title=f"{component_name} Breakdown",
                height=400
            )
            st.plotly_chart(fig, width='stretch', key=f"radar_chart_{version_id}_{component_name}")
        
        # Metric cards
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Code Quality", f"{scores.get('code_quality', 0)}%", delta=f"{scores.get('code_quality', 0) - 75}%")
            st.metric("Test Coverage", f"{scores.get('test_coverage', 0)}%", delta=f"{scores.get('test_coverage', 0) - 75}%")
        
        with col2:
            st.metric("Documentation", f"{scores.get('documentation', 0)}%", delta=f"{scores.get('documentation', 0) - 75}%")
            st.metric("Logging", f"{scores.get('logging', 0)}%", delta=f"{scores.get('logging', 0) - 75}%")
        
        with col3:
            st.metric("Security", f"{scores.get('security', 0)}%", delta=f"{scores.get('security', 0) - 75}%")
            st.metric("QA Remarks", f"{scores.get('qa_remarks', 0)}%", delta=f"{scores.get('qa_remarks', 0) - 75}%")
    
    # Comments and Recommendations Section
    st.markdown("---")
    st.markdown("#### 💬 Manager Comments & Recommendations")
    
    # Text area for comments
    comment_key = f"comment_{version_id}_{component_name}"
    comment = st.text_area(
        "Add your comments:",
        value=st.session_state.get(comment_key, ""),
        key=comment_key,
        height=100,
        placeholder="e.g., Missing test cases for authentication module, README needs update..."
    )
    
    # Recommendation checkboxes
    col1, col2, col3 = st.columns(3)
    
    with col1:
        missing_tests = st.checkbox(
            "Missing Test Cases",
            key=f"missing_tests_{version_id}_{component_name}",
            value=st.session_state.get(f"missing_tests_{version_id}_{component_name}", False)
        )
    
    with col2:
        readme_update = st.checkbox(
            "README Documentation Update",
            key=f"readme_{version_id}_{component_name}",
            value=st.session_state.get(f"readme_{version_id}_{component_name}", False)
        )
    
    with col3:
        utility_modification = st.checkbox(
            "Code Utility Function Modification",
            key=f"utility_{version_id}_{component_name}",
            value=st.session_state.get(f"utility_{version_id}_{component_name}", False)
        )
    
    # Mandatory recommendation toggle
    is_mandatory = st.checkbox(
        "Mark as Mandatory Recommendation",
        key=f"mandatory_{version_id}_{component_name}",
        value=st.session_state.get(f"mandatory_{version_id}_{component_name}", False)
    )
    
    # Save button
    if st.button("💾 Save Recommendations", key=f"save_{version_id}_{component_name}"):
        recommendations = {
            "version_id": version_id,
            "component": component_name,
            "comment": comment,
            "missing_tests": missing_tests,
            "readme_update": readme_update,
            "utility_modification": utility_modification,
            "is_mandatory": is_mandatory,
            "timestamp": datetime.now().isoformat()
        }
        
        if is_mandatory:
            save_mandatory_recommendations(recommendations)
            st.success(f"✅ Mandatory recommendation saved for {component_name}!")
        else:
            st.info(f"💡 Recommendation saved (non-mandatory) for {component_name}")
    
    st.markdown("---")

def render_current_review_analytics(version_id, components):
    """Render simple analytics for the current review version"""
    st.markdown("### 📊 Component Scores Overview")
    
    # Component scores breakdown
    component_names = ['Code Quality', 'Logging', 'Documentation', 'Test Cases Coverage', 'QA Remarks', 'Security Vulnerability']
    component_keys = ['code_quality', 'logging', 'documentation', 'test_coverage', 'qa_remarks', 'security']
    
    # Display component scores in a simple grid with progress bars
    cols = st.columns(3)
    
    for idx, (name, key) in enumerate(zip(component_names, component_keys)):
        comp_data = components.get(key, {})
        score = comp_data.get('current', 0)
        score_class = get_score_class(score)
        
        with cols[idx % 3]:
            st.markdown(f"**{name}**")
            st.markdown(f"<span class='{score_class}' style='padding: 0.5rem 1rem; border-radius: 20px; display: inline-block; font-size: 1.2rem; font-weight: bold;'>{format_score(score)}</span>", unsafe_allow_html=True)
            st.progress(score / 100)
            st.markdown("<br>", unsafe_allow_html=True)

def render_current_review(version):
    """Render the current version under review with enhanced analytics"""
    version_id = version['id']
    version_name = version['name']
    version_date = version['date']
    overall_score = version['overall_score']
    
    # Version card
    st.markdown(f"""
        <div class="version-card">
            <div class="version-header">
                <div class="version-title">📦 {version_name}</div>
                <div class="overall-score">{format_score(overall_score)}</div>
            </div>
            <div style="opacity: 0.9;">📅 {version_date} | Status: {version.get('status', 'Unknown')}</div>
        </div>
    """, unsafe_allow_html=True)
    
    # Get component scores
    components = get_component_scores(version_id)
    
    # Enhanced Analytics Section
    render_current_review_analytics(version_id, components)
    
    st.markdown("---")
    st.markdown("### 📋 Component Details & Recommendations")
    
    # Component tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📝 Code Quality",
        "📊 Logging",
        "📚 Documentation",
        "🧪 Test Coverage",
        "✅ QA Remarks",
        "🔒 Security"
    ])
    
    with tab1:
        render_component_scores(
            version_id,
            "Code Quality",
            components.get("code_quality", {}),
            components.get("code_quality_history", [])
        )
    
    with tab2:
        render_component_scores(
            version_id,
            "Logging",
            components.get("logging", {}),
            components.get("logging_history", [])
        )
    
    with tab3:
        render_component_scores(
            version_id,
            "Documentation",
            components.get("documentation", {}),
            components.get("documentation_history", [])
        )
    
    with tab4:
        render_component_scores(
            version_id,
            "Test Cases Coverage",
            components.get("test_coverage", {}),
            components.get("test_coverage_history", [])
        )
    
    with tab5:
        render_component_scores(
            version_id,
            "QA Remarks",
            components.get("qa_remarks", {}),
            components.get("qa_remarks_history", [])
        )
    
    with tab6:
        render_component_scores(
            version_id,
            "Security Vulnerability",
            components.get("security", {}),
            components.get("security_history", [])
        )

def render_historical_comparison():
    """Render historical version comparison with line charts"""
    st.markdown("### 📈 Historical Version Comparison")
    
    comparison_data, all_versions = get_all_versions_for_comparison()
    
    if not comparison_data:
        st.warning("No historical data available for comparison.")
        return
    
    # Component tabs for comparison
    comp_tabs = st.tabs([
        "📝 Code Quality",
        "📊 Logging",
        "📚 Documentation",
        "🧪 Test Coverage",
        "✅ QA Remarks",
        "🔒 Security"
    ])
    
    component_mapping = {
        0: 'Code Quality',
        1: 'Logging',
        2: 'Documentation',
        3: 'Test Cases Coverage',
        4: 'QA Remarks',
        5: 'Security Vulnerability'
    }
    
    for idx, tab in enumerate(comp_tabs):
        component_name = component_mapping[idx]
        with tab:
            st.markdown(f"#### {component_name} - Version Trend")
            
            component_scores = comparison_data.get(component_name, [])
            
            if component_scores:
                # Prepare data for line chart
                df = pd.DataFrame(component_scores)
                df = df.sort_values('date')  # Sort by date ascending
                
                # Create line chart
                fig = px.line(
                    df,
                    x='version_name',
                    y='score',
                    markers=True,
                    title=f"{component_name} Score Trend Across Versions",
                    labels={'version_name': 'Version', 'score': 'Score (%)'},
                    color_discrete_sequence=['#667eea']
                )
                
                # Add status-based coloring
                for i, row in df.iterrows():
                    color = '#10b981' if row['status'] == 'Completed' else '#f59e0b'
                    fig.add_scatter(
                        x=[row['version_name']],
                        y=[row['score']],
                        mode='markers',
                        marker=dict(size=12, color=color, symbol='circle'),
                        name=row['status'],
                        showlegend=False
                    )
                
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    height=500,
                    xaxis_title="Version",
                    yaxis_title="Score (%)",
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, width='stretch', key=f"comparison_{component_name}")
                
                # Show data table
                st.markdown("#### 📊 Detailed Data")
                display_df = df[['version_name', 'date', 'score', 'status']].copy()
                display_df.columns = ['Version', 'Date', 'Score (%)', 'Status']
                st.dataframe(display_df, width='stretch', hide_index=True)
                
                # Statistics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Average Score", f"{df['score'].mean():.1f}%")
                with col2:
                    st.metric("Highest Score", f"{df['score'].max():.1f}%")
                with col3:
                    st.metric("Lowest Score", f"{df['score'].min():.1f}%")
                with col4:
                    trend = "📈 Improving" if len(df) > 1 and df['score'].iloc[-1] > df['score'].iloc[0] else "📉 Declining" if len(df) > 1 else "➡️ Stable"
                    st.metric("Trend", trend)
            else:
                st.info(f"No historical data available for {component_name}")

def main():
    # Header
    st.markdown('<div class="main-header">📊 Manager Review Dashboard</div>', unsafe_allow_html=True)
    
    # Sidebar filters
    with st.sidebar:
        st.header("🔍 Filters")
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now().date(), datetime.now().date()),
            key="date_filter"
        )
        
        st.markdown("---")
        st.markdown("### 📈 Quick Stats")
        
        # Calculate stats from versions
        versions = get_review_versions()
        total_versions = len(versions)
        pending = len([v for v in versions if v.get('status') in ['Pending Review', 'In Review']])
        completed = len([v for v in versions if v.get('status') == 'Completed'])
        avg_score = sum(v.get('overall_score', 0) for v in versions) / total_versions if total_versions > 0 else 0
        
        st.metric("Total Versions", total_versions)
        st.metric("Pending Reviews", pending)
        st.metric("Completed", completed)
        st.metric("Avg. Score", f"{avg_score:.1f}%")
        
        # Progress indicator
        st.markdown("---")
        st.markdown("### 📊 Overall Progress")
        completion_rate = ((total_versions - pending) / total_versions * 100) if total_versions > 0 else 0
        st.progress(completion_rate / 100)
        st.caption(f"{completion_rate:.1f}% Complete")
    
    # Main tabs
    tab1, tab2 = st.tabs(["🔍 Current Review", "📊 Historical Comparison"])
    
    with tab1:
        # Get latest version under review
        latest_version = get_latest_review_version()
        
        if latest_version:
            render_current_review(latest_version)
        else:
            st.warning("No version is currently under review.")
            st.info("All versions have been completed or no versions are available.")
    
    with tab2:
        render_historical_comparison()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; padding: 2rem;'>"
        "Manager Review Dashboard v1.0 | All recommendations are tracked and saved"
        "</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

