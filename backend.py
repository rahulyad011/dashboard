"""
Backend module for Manager Review Dashboard
This is a placeholder module - implement actual data retrieval logic here
"""
from datetime import datetime, timedelta
import json
import os

# Directory for storing recommendations
RECOMMENDATIONS_DIR = "recommendations"

def ensure_recommendations_dir():
    """Ensure recommendations directory exists"""
    if not os.path.exists(RECOMMENDATIONS_DIR):
        os.makedirs(RECOMMENDATIONS_DIR)

def get_review_versions():
    """
    Get list of review versions
    TODO: Replace with actual data source (database, API, etc.)
    """
    # Placeholder data - replace with actual implementation
    return [
        {
            "id": "v1.2.3",
            "name": "Version 1.2.3",
            "date": "2024-01-15",
            "overall_score": 85,
            "status": "In Review"
        },
        {
            "id": "v1.2.2",
            "name": "Version 1.2.2",
            "date": "2024-01-10",
            "overall_score": 78,
            "status": "Completed"
        },
        {
            "id": "v1.2.1",
            "name": "Version 1.2.1",
            "date": "2024-01-05",
            "overall_score": 72,
            "status": "Completed"
        },
        {
            "id": "v1.2.0",
            "name": "Version 1.2.0",
            "date": "2024-01-01",
            "overall_score": 68,
            "status": "Completed"
        }
    ]

def get_component_scores(version_id):
    """
    Get component scores for a specific version
    TODO: Replace with actual data source
    """
    # Placeholder data - replace with actual implementation
    base_scores = {
        "code_quality": {
            "current": 88,
            "code_quality": 88,
            "test_coverage": 85,
            "documentation": 90,
            "logging": 82,
            "security": 87,
            "qa_remarks": 85
        },
        "logging": {
            "current": 75,
            "code_quality": 80,
            "test_coverage": 70,
            "documentation": 75,
            "logging": 75,
            "security": 80,
            "qa_remarks": 70
        },
        "documentation": {
            "current": 82,
            "code_quality": 85,
            "test_coverage": 80,
            "documentation": 82,
            "logging": 78,
            "security": 85,
            "qa_remarks": 80
        },
        "test_coverage": {
            "current": 90,
            "code_quality": 92,
            "test_coverage": 90,
            "documentation": 88,
            "logging": 85,
            "security": 90,
            "qa_remarks": 88
        },
        "qa_remarks": {
            "current": 78,
            "code_quality": 80,
            "test_coverage": 75,
            "documentation": 78,
            "logging": 75,
            "security": 80,
            "qa_remarks": 78
        },
        "security": {
            "current": 85,
            "code_quality": 88,
            "test_coverage": 82,
            "documentation": 85,
            "logging": 80,
            "security": 85,
            "qa_remarks": 83
        }
    }
    
    # Add version history (placeholder)
    history_data = []
    for i in range(3):
        history_data.append({
            "Version": f"v1.2.{2-i}",
            "Date": (datetime.now() - timedelta(days=(i+1)*5)).strftime("%Y-%m-%d"),
            "Score": base_scores["code_quality"]["current"] - (i * 3),
            "Status": "Completed" if i > 0 else "In Review"
        })
    
    return {
        "code_quality": base_scores["code_quality"],
        "code_quality_history": history_data,
        "logging": base_scores["logging"],
        "logging_history": history_data,
        "documentation": base_scores["documentation"],
        "documentation_history": history_data,
        "test_coverage": base_scores["test_coverage"],
        "test_coverage_history": history_data,
        "qa_remarks": base_scores["qa_remarks"],
        "qa_remarks_history": history_data,
        "security": base_scores["security"],
        "security_history": history_data
    }

def save_mandatory_recommendations(recommendation_data):
    """
    Save mandatory recommendations to a structured .md file
    TODO: Enhance with better file organization and formatting
    """
    ensure_recommendations_dir()
    
    version_id = recommendation_data.get("version_id", "unknown")
    component = recommendation_data.get("component", "unknown")
    timestamp = recommendation_data.get("timestamp", datetime.now().isoformat())
    
    # Create filename based on version and component
    safe_component = component.lower().replace(" ", "_")
    filename = f"{version_id}_{safe_component}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filepath = os.path.join(RECOMMENDATIONS_DIR, filename)
    
    # Format recommendation content
    content = f"""# Mandatory Recommendation

## Version Information
- **Version ID:** {version_id}
- **Component:** {component}
- **Date:** {timestamp}
- **Status:** 🔴 MANDATORY

## Recommendation Details

### Comment
{recommendation_data.get('comment', 'No comment provided')}

### Required Actions
"""
    
    if recommendation_data.get("missing_tests"):
        content += "- ❌ **Missing Test Cases** - Must be addressed\n"
    
    if recommendation_data.get("readme_update"):
        content += "- 📚 **README Documentation Update** - Must be addressed\n"
    
    if recommendation_data.get("utility_modification"):
        content += "- 🔧 **Code Utility Function Modification** - Must be addressed\n"
    
    content += f"""
## Next Steps
This recommendation has been marked as **MANDATORY** and must be completed before moving to the developer stage.

---
*Generated automatically by Manager Review Dashboard*
"""
    
    # Save to file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    # Also save to a master recommendations file
    master_file = os.path.join(RECOMMENDATIONS_DIR, "MANDATORY_RECOMMENDATIONS.md")
    
    # Append to master file
    with open(master_file, 'a', encoding='utf-8') as f:
        f.write(f"\n---\n\n{content}\n")
    
    return filepath

def get_mandatory_recommendations():
    """
    Get all mandatory recommendations
    TODO: Implement reading from files or database
    """
    ensure_recommendations_dir()
    master_file = os.path.join(RECOMMENDATIONS_DIR, "MANDATORY_RECOMMENDATIONS.md")
    
    if os.path.exists(master_file):
        with open(master_file, 'r', encoding='utf-8') as f:
            return f.read()
    return "No mandatory recommendations found."

def get_latest_review_version():
    """
    Get the latest version that is under review
    Returns None if no version is under review
    """
    versions = get_review_versions()
    review_versions = [v for v in versions if v.get('status') in ['In Review', 'Pending Review']]
    if review_versions:
        # Sort by date descending and return the latest
        review_versions.sort(key=lambda x: x.get('date', ''), reverse=True)
        return review_versions[0]
    return None

def get_all_versions_for_comparison():
    """
    Get all historical versions with their component scores for comparison
    Returns a dictionary with component names as keys and lists of version scores as values
    """
    versions = get_review_versions()
    # Sort by date descending (newest first)
    versions.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    # Component mapping
    components = {
        'Code Quality': 'code_quality',
        'Logging': 'logging',
        'Documentation': 'documentation',
        'Test Cases Coverage': 'test_coverage',
        'QA Remarks': 'qa_remarks',
        'Security Vulnerability': 'security'
    }
    
    comparison_data = {}
    
    for component_name, component_key in components.items():
        component_scores = []
        for version in versions:
            version_scores = get_component_scores(version['id'])
            component_data = version_scores.get(component_key, {})
            component_scores.append({
                'version_id': version['id'],
                'version_name': version['name'],
                'date': version['date'],
                'score': component_data.get('current', 0),
                'status': version.get('status', 'Unknown')
            })
        comparison_data[component_name] = component_scores
    
    return comparison_data, versions

