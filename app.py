import streamlit as st
import pandas as pd
from datetime import datetime
from backend import (
    get_review_versions,
    get_component_scores,
    save_mandatory_recommendations,
    get_latest_review_version,
    get_all_versions_for_comparison,
    get_component_breakdown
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

# Component target thresholds
COMPONENT_TARGETS = {
    'code_quality': 80,
    'logging': 75,
    'documentation': 70,
    'test_coverage': 75,
    'qa_remarks': 80,
    'security': 85
}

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

def get_status_icon(score, target=None):
    """Get status icon based on score and target"""
    if target is not None:
        if score >= target:
            return "🟢"
        elif score >= target - 5:
            return "🟡"
        else:
            return "🔴"
    else:
        if score >= 80:
            return "🟢"
        elif score >= 60:
            return "🟡"
        else:
            return "🔴"

def get_readiness_status(overall_score):
    """Get overall readiness status"""
    if overall_score >= 85:
        return ("🟢", "READY FOR REVIEW", "ready")
    elif overall_score >= 70:
        return ("🟡", "NEEDS ATTENTION", "warning")
    else:
        return ("🔴", "NOT READY", "critical")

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

def calculate_component_stats(components):
    """Calculate statistics for all components"""
    component_names = ['Code Quality', 'Logging', 'Documentation', 'Test Cases Coverage', 'QA Remarks', 'Security Vulnerability']
    component_keys = ['code_quality', 'logging', 'documentation', 'test_coverage', 'qa_remarks', 'security']
    
    ready_count = 0
    needs_attention_count = 0
    critical_count = 0
    
    component_data = []
    
    for name, key in zip(component_names, component_keys):
        comp_data = components.get(key, {})
        score = comp_data.get('current', 0)
        target = COMPONENT_TARGETS.get(key, 75)
        status_icon = get_status_icon(score, target)
        meets_target = score >= target
        
        component_data.append({
            'name': name,
            'key': key,
            'score': score,
            'target': target,
            'icon': status_icon,
            'meets_target': meets_target
        })
        
        if score >= target:
            ready_count += 1
        elif score >= target - 5:
            needs_attention_count += 1
        else:
            critical_count += 1
    
    return component_data, ready_count, needs_attention_count, critical_count

def render_component_scores(version_id, component_name, scores, version_history):
    """Render component scores with history and comment section"""
    st.markdown(f"### {component_name}")
    
    # Current version score with progress bar
    current_score = scores.get('current', 0)
    score_class = get_score_class(current_score)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"**Current Score:** <span class='{score_class}' style='padding: 0.5rem 1rem; border-radius: 20px; display: inline-block;'>{format_score(current_score)}</span>", unsafe_allow_html=True)
        # Progress bar
        st.progress(current_score / 100)
    with col2:
        if st.button("📊 View History", key=f"history_{version_id}_{component_name}", use_container_width=True):
            st.session_state[f"show_history_{version_id}_{component_name}"] = not st.session_state.get(f"show_history_{version_id}_{component_name}", False)
    
    # Show history (both chart and table) if expanded
    if st.session_state.get(f"show_history_{version_id}_{component_name}", False):
        if version_history:
            history_df = pd.DataFrame(version_history)
            
            # Show chart
            if 'Score' in history_df.columns:
                st.markdown("#### 📈 Score Trend")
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
            
            # Show history table
            st.markdown("#### 📋 Version History Table")
            st.dataframe(history_df, width='stretch', hide_index=True)
        else:
            st.info("No previous versions available")
    
    st.markdown("---")

def render_status_dashboard_card(version_name, version_date, overall_score, ready_count, needs_attention_count, critical_count):
    """Render status dashboard card at the top"""
    status_icon, status_text, status_class = get_readiness_status(overall_score)
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; 
                    border-radius: 15px; 
                    margin-bottom: 2rem;
                    color: white;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div>
                    <h2 style="margin: 0; font-size: 1.8rem;">📦 {version_name}</h2>
                    <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">📅 {version_date}</p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 2.5rem; font-weight: bold; margin-bottom: 0.5rem;">{format_score(overall_score)}</div>
                    <div style="background: rgba(255, 255, 255, 0.2); padding: 0.5rem 1rem; border-radius: 10px; font-size: 1.2rem; font-weight: bold;">
                        {status_icon} {status_text}
                    </div>
                </div>
            </div>
            <div style="background: rgba(255, 255, 255, 0.1); padding: 1rem; border-radius: 10px; margin-top: 1rem;">
                <div style="display: flex; justify-content: space-around; text-align: center;">
                    <div>
                        <div style="font-size: 2rem; font-weight: bold;">✅ {ready_count}</div>
                        <div style="font-size: 0.9rem; opacity: 0.9;">Components Ready</div>
                    </div>
                    <div>
                        <div style="font-size: 2rem; font-weight: bold;">⚠️ {needs_attention_count}</div>
                        <div style="font-size: 0.9rem; opacity: 0.9;">Need Attention</div>
                    </div>
                    <div>
                        <div style="font-size: 2rem; font-weight: bold;">❌ {critical_count}</div>
                        <div style="font-size: 0.9rem; opacity: 0.9;">Critical Issues</div>
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def render_component_breakdown(version_id, component_name, component_key, breakdown, full_version_id, unique_suffix=""):
    """Render detailed breakdown of component score with sub-components"""
    st.markdown(f"### 🔍 Score Breakdown: {component_name}")
    
    # Overall score
    overall_score = breakdown.get('overall_score', 0)
    status_icon = get_status_icon(overall_score)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(f"""
            <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                <div style="font-size: 1.5rem; font-weight: bold; color: #333;">
                    {status_icon} Overall Score: <span style="color: #667eea;">{overall_score}%</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if breakdown.get('note'):
            st.warning(breakdown['note'])
    
    # Component wise review analysis
    if breakdown.get('manager_comments'):
        st.markdown("**💬 Component wise review analysis:**")
        st.info(breakdown['manager_comments'])
    
    # Sub-components breakdown
    st.markdown("**📊 Sub-Component Scores:**")
    
    subcomponents = breakdown.get('subcomponents', [])
    
    for idx, sub in enumerate(subcomponents):
        sub_score = sub.get('score', 0)
        sub_name = sub.get('name', 'Unknown')
        justification = sub.get('justification', 'No justification provided.')
        recommended_comments = sub.get('recommended_comments', [])
        
        sub_status_icon = get_status_icon(sub_score)
        sub_color = "#10b981" if sub_score >= 80 else "#f59e0b" if sub_score >= 60 else "#ef4444"
        
        # Create unique key for this sub-component
        sub_key = f"{version_id}_{component_name}_{sub_name}_{idx}"
        
        with st.expander(f"{sub_status_icon} {sub_name}: {sub_score}%", expanded=False):
            st.markdown(f"""
                <div style="margin-bottom: 1rem;">
                    <div style="background: #f0f0f0; border-radius: 5px; height: 8px; overflow: hidden; margin-bottom: 0.5rem;">
                        <div style="background: {sub_color}; height: 100%; width: {sub_score}%;"></div>
                    </div>
                    <div style="color: #666; font-size: 0.9rem; margin-bottom: 1rem;">
                        <strong>Justification:</strong> {justification}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            # Show recommended comments with selection options
            if recommended_comments:
                st.markdown("**🤖 AI Recommended Comments:**")
                st.caption("Select comments and mark them as mandatory (blocks release) or important (can be done later)")
                
                for comment_idx, comment in enumerate(recommended_comments):
                    comment_key = f"comment_{sub_key}_{comment_idx}"
                    select_key = f"select_{sub_key}_{comment_idx}"
                    priority_key = f"priority_{sub_key}_{comment_idx}"
                    
                    col1, col2 = st.columns([3, 2])
                    
                    with col1:
                        selected = st.checkbox(
                            comment,
                            key=select_key,
                            value=st.session_state.get(select_key, False)
                        )
                    
                    if selected:
                        with col2:
                            # Initialize priority if not set
                            if priority_key not in st.session_state:
                                st.session_state[priority_key] = "normal"
                            
                            # Use radio buttons for mutual exclusivity
                            priority = st.radio(
                                "Priority:",
                                options=["normal", "important", "mandatory"],
                                format_func=lambda x: {
                                    "normal": "💡 Normal",
                                    "important": "⚠️ Important (Can be done later)",
                                    "mandatory": "🔴 Mandatory (Blocks release)"
                                }[x],
                                key=priority_key,
                                index=["normal", "important", "mandatory"].index(st.session_state.get(priority_key, "normal")),
                                horizontal=True
                            )
                    
                    st.markdown("---")
                
                # Save selected recommended comments
                if st.button(f"💾 Save Selected Comments", key=f"save_recommended_{sub_key}"):
                    selected_comments = []
                    for comment_idx, comment in enumerate(recommended_comments):
                        select_key = f"select_{sub_key}_{comment_idx}"
                        priority_key = f"priority_{sub_key}_{comment_idx}"
                        
                        if st.session_state.get(select_key, False):
                            priority = st.session_state.get(priority_key, "normal")
                            comment_data = {
                                "comment": comment,
                                "component": component_name,
                                "sub_component": sub_name,
                                "priority": priority,
                                "timestamp": datetime.now().isoformat()
                            }
                            selected_comments.append(comment_data)
                    
                    if selected_comments:
                        # Store in session state for display
                        saved_comments_key = f"saved_comments_{full_version_id}"
                        if saved_comments_key not in st.session_state:
                            st.session_state[saved_comments_key] = []
                        st.session_state[saved_comments_key].extend(selected_comments)
                        
                        # Save to recommendations file
                        recommendations = {
                            "version_id": version_id,
                            "component": component_name,
                            "sub_component": sub_name,
                            "selected_comments": selected_comments,
                            "timestamp": datetime.now().isoformat()
                        }
                        
                        # Check if any are mandatory
                        has_mandatory = any(c["priority"] == "mandatory" for c in selected_comments)
                        
                        if has_mandatory:
                            save_mandatory_recommendations(recommendations)
                            st.success(f"✅ Saved {len(selected_comments)} comment(s) for {sub_name} (including mandatory items)")
                        else:
                            save_mandatory_recommendations(recommendations)  # Save all comments
                            st.info(f"💡 Saved {len(selected_comments)} comment(s) for {sub_name}")
                    else:
                        st.warning("No comments selected")
            
            # Any Additional Comments Section for this component
            st.markdown("---")
            st.markdown("#### ✍️ Any Additional Comments")
            
            # Create unique keys using component_key, unique_suffix, and subcomponent index to prevent collisions
            # Include subcomponent index (idx) to ensure each subcomponent has unique keys
            if unique_suffix:
                unique_id = f"{version_id}_{component_key}{unique_suffix}_sub{idx}"
            else:
                # Fallback: use component name as additional uniqueness factor
                safe_name = component_name.replace(" ", "_").replace("&", "and").replace("-", "_")
                unique_id = f"{version_id}_{component_key}_{safe_name}_sub{idx}"
            
            comment_key = f"additional_comment_{unique_id}"
            priority_key = f"additional_comment_priority_{unique_id}"
            save_button_key = f"save_additional_{unique_id}"
            
            # Text area for comments
            comment = st.text_area(
                "Add any additional comments for this component:",
                value=st.session_state.get(comment_key, ""),
                key=comment_key,
                height=100,
                placeholder="Add any additional comments or notes for this component..."
            )
            
            # Priority selection with radio buttons
            if priority_key not in st.session_state:
                st.session_state[priority_key] = "important"
            
            priority = st.radio(
                "Priority:",
                options=["normal", "important", "mandatory"],
                format_func=lambda x: {
                    "normal": "💡 Normal",
                    "important": "⚠️ Important (Can be done later)",
                    "mandatory": "🔴 Mandatory (Blocks release)"
                }[x],
                key=priority_key,
                index=["normal", "important", "mandatory"].index(st.session_state.get(priority_key, "important")),
                horizontal=True
            )
            
            # Save button
            if st.button(f"💾 Save Additional Comment", key=save_button_key):
                if comment.strip():
                    comment_data = {
                        "comment": comment,
                        "component": component_name,
                        "sub_component": "",
                        "priority": priority,
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    # Store in session state
                    manual_comments_key = f"manual_comments_{full_version_id}"
                    if manual_comments_key not in st.session_state:
                        st.session_state[manual_comments_key] = []
                    st.session_state[manual_comments_key].append(comment_data)
                    
                    # Save to file
                    recommendations = {
                        "version_id": version_id,
                        "component": component_name,
                        "selected_comments": [comment_data],
                        "timestamp": datetime.now().isoformat()
                    }
                    save_mandatory_recommendations(recommendations)
                    
                    # Clear the text area by deleting the key from session state
                    # This allows the widget to reset to empty on next render
                    if comment_key in st.session_state:
                        del st.session_state[comment_key]
                    st.success(f"✅ Additional comment saved as {priority}!")
                    st.rerun()
                else:
                    st.warning("Please enter a comment before saving.")

def render_component_grid(component_data, version_id):
    """Render component status grid with visual indicators and expandable breakdowns"""
    st.markdown("### 📊 Component Status Overview")
    
    # Traffic light status row
    status_icons = " ".join([comp['icon'] for comp in component_data])
    status_names = " | ".join([comp['name'] for comp in component_data])
    
    st.markdown(f"""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem;">
            <div style="font-size: 1.5rem; text-align: center; margin-bottom: 0.5rem;">
                {status_icons}
            </div>
            <div style="font-size: 0.9rem; color: #666; text-align: center;">
                {status_names}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Component cards in grid (2 rows of 3)
    cols1 = st.columns(3)
    cols2 = st.columns(3)
    
    for idx, comp in enumerate(component_data):
        cols = cols1 if idx < 3 else cols2
        col_idx = idx if idx < 3 else idx - 3
        
        with cols[col_idx]:
            # Determine status text and color
            if comp['meets_target']:
                status_text = "✅ Meets Standard"
                status_color = "#10b981"
            elif comp['score'] >= comp['target'] - 5:
                status_text = "⚠️ Close to Target"
                status_color = "#f59e0b"
            else:
                status_text = "❌ Below Target"
                status_color = "#ef4444"
            
            gap = comp['score'] - comp['target']
            gap_text = f"({gap:+.0f}%)" if gap != 0 else "(On Target)"
            
            # Short name for display
            short_name = comp['name'].replace(' Cases Coverage', '').replace(' Vulnerability', '')
            
            # Component card
            st.markdown(f"""
                <div style="background: white; 
                            padding: 1.5rem; 
                            border-radius: 10px; 
                            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                            border-left: 4px solid {status_color};
                            margin-bottom: 1rem;
                            height: 100%;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                        <h3 style="margin: 0; font-size: 1rem; color: #333;">{short_name}</h3>
                        <span style="font-size: 1.8rem;">{comp['icon']}</span>
                    </div>
                    <div style="font-size: 2rem; font-weight: bold; color: {status_color}; margin-bottom: 0.5rem;">
                        {comp['score']}%
                    </div>
                    <div style="margin-bottom: 0.5rem;">
                        <div style="background: #f0f0f0; border-radius: 5px; height: 10px; overflow: hidden;">
                            <div style="background: {status_color}; height: 100%; width: {comp['score']}%; transition: width 0.3s;"></div>
                        </div>
                    </div>
                    <div style="font-size: 0.8rem; color: #666; margin-bottom: 0.3rem;">
                        Target: {comp['target']}% {gap_text}
                    </div>
                    <div style="font-size: 0.85rem; color: {status_color}; font-weight: 500;">
                        {status_text}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            # Button to view breakdown (will show full width below grid)
            breakdown_key = f"show_breakdown_{version_id}_{comp['key']}"
            if st.button(f"🔍 View Score Breakdown", key=f"btn_{version_id}_{comp['key']}", use_container_width=True):
                st.session_state[breakdown_key] = not st.session_state.get(breakdown_key, False)
    
    # Show breakdowns in full width below the grid
    for idx, comp in enumerate(component_data):
        breakdown_key = f"show_breakdown_{version_id}_{comp['key']}"
        if st.session_state.get(breakdown_key, False):
            st.markdown("---")
            # Use container to isolate each breakdown and prevent key collisions
            with st.container():
                # Get breakdown data
                breakdown_data_key = f"breakdown_{version_id}_{comp['key']}"
                if breakdown_data_key not in st.session_state:
                    with st.spinner(f"Analyzing {comp['name']}..."):
                        breakdown = get_component_breakdown(version_id, comp['key'], comp['name'])
                        st.session_state[breakdown_data_key] = breakdown
                else:
                    breakdown = st.session_state[breakdown_data_key]
                
                # Use index and component key to ensure uniqueness - idx ensures each breakdown has unique keys
                render_component_breakdown(version_id, comp['name'], comp['key'], breakdown, version_id, f"_idx{idx}")

def render_checklist_view(component_data):
    """Render checklist view for component standards"""
    st.markdown("### ✅ Review Checklist")
    
    checklist_items = []
    for comp in component_data:
        if comp['meets_target']:
            icon = "✅"
            status = "meets standards"
        else:
            icon = "⚠️"
            status = "needs improvement"
        
        checklist_items.append(
            f"{icon} **{comp['name']}** {status} ({comp['score']}% {'≥' if comp['meets_target'] else '<'} {comp['target']}%)"
        )
    
    for item in checklist_items:
        st.markdown(f"- {item}")

def render_current_review_analytics(version_id, components):
    """Render enhanced analytics for the current review version"""
    # Calculate component statistics
    component_data, ready_count, needs_attention_count, critical_count = calculate_component_stats(components)
    
    # Render component grid with breakdowns
    render_component_grid(component_data, version_id)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Render checklist view
    render_checklist_view(component_data)

def render_current_review(version):
    """Render the current version under review with enhanced analytics"""
    version_id = version['id']
    version_name = version['name']
    version_date = version['date']
    overall_score = version['overall_score']
    
    # Get component scores
    components = get_component_scores(version_id)
    
    # Calculate statistics
    component_data, ready_count, needs_attention_count, critical_count = calculate_component_stats(components)
    
    # Render status dashboard card
    render_status_dashboard_card(version_name, version_date, overall_score, ready_count, needs_attention_count, critical_count)
    
    # Enhanced Analytics Section
    render_current_review_analytics(version_id, components)
    
    # Manager's Comments & Recommendations Section
    st.markdown("---")
    st.markdown("### 💬 Manager's Comments & Recommendations")
    
    saved_comments_key = f"saved_comments_{version_id}"
    saved_comments = st.session_state.get(saved_comments_key, [])
    manual_comments_key = f"manual_comments_{version_id}"
    manual_comments = st.session_state.get(manual_comments_key, [])
    
    all_comments = saved_comments + manual_comments
    
    if all_comments:
        # Group by priority
        mandatory_comments = [c for c in all_comments if c.get("priority") == "mandatory"]
        important_comments = [c for c in all_comments if c.get("priority") == "important"]
        normal_comments = [c for c in all_comments if c.get("priority") == "normal"]
        
        if mandatory_comments:
            st.markdown("#### 🔴 Mandatory Comments (Blocks Release)")
            for idx, comment_data in enumerate(mandatory_comments, 1):
                component = comment_data.get("component", "Unknown")
                sub_component = comment_data.get("sub_component", "")
                comment_text = comment_data.get("comment", "")
                sub_comp_text = f" → {sub_component}" if sub_component else ""
                st.markdown(f"{idx}. **{comment_text}**")
                st.caption(f"Component: {component}{sub_comp_text}")
        
        if important_comments:
            st.markdown("#### ⚠️ Important Comments (Can be done later)")
            for idx, comment_data in enumerate(important_comments, 1):
                component = comment_data.get("component", "Unknown")
                sub_component = comment_data.get("sub_component", "")
                comment_text = comment_data.get("comment", "")
                sub_comp_text = f" → {sub_component}" if sub_component else ""
                st.markdown(f"{idx}. **{comment_text}**")
                st.caption(f"Component: {component}{sub_comp_text}")
        
        if normal_comments:
            st.markdown("#### 💡 Normal Comments")
            for idx, comment_data in enumerate(normal_comments, 1):
                component = comment_data.get("component", "Unknown")
                sub_component = comment_data.get("sub_component", "")
                comment_text = comment_data.get("comment", "")
                sub_comp_text = f" → {sub_component}" if sub_component else ""
                st.markdown(f"{idx}. **{comment_text}**")
                st.caption(f"Component: {component}{sub_comp_text}")
    else:
        st.info("No comments selected yet. Select comments from the score breakdowns above or add manual comments below.")
    
    # Approval Section
    st.markdown("---")
    st.markdown("### ✅ Review Approval")
    
    # Reuse comments data from above
    if all_comments:
        mandatory_comments = [c for c in all_comments if c.get("priority") == "mandatory"]
    else:
        mandatory_comments = []
    
    if mandatory_comments:
        st.warning(f"⚠️ **Cannot approve release**: {len(mandatory_comments)} mandatory comment(s) must be resolved first.")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Move to Development Stage", key=f"move_to_dev_blocked_{version_id}", use_container_width=True, type="primary"):
                st.success("✅ Version moved to development stage. All mandatory comments must be resolved before approval.")
                # Here you would typically update the version status in your backend
        with col2:
            st.button("❌ Cancel", key=f"cancel_{version_id}", use_container_width=True, disabled=True)
    else:
        st.success("✅ **Ready for approval**: No mandatory comments found.")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Approve Release", key=f"approve_{version_id}", use_container_width=True, type="primary"):
                st.success("✅ Release approved! Version is ready for deployment.")
                # Here you would typically update the version status in your backend
        with col2:
            if st.button("🔄 Move to Development Stage", key=f"move_to_dev_ready_{version_id}", use_container_width=True):
                st.info("ℹ️ Version moved to development stage for further work.")
                # Here you would typically update the version status in your backend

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

