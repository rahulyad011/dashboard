"""
Backend module for Manager Review Dashboard
This is a placeholder module - implement actual data retrieval logic here
"""
from datetime import datetime, timedelta
import json
import os

# Try to import and load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Environment variables from .env file won't be loaded.")
    pass

# Try to import OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    print("Warning: openai package not installed. LLM features will be disabled.")
    OpenAI = None
    OPENAI_AVAILABLE = False

# Initialize OpenAI client
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai_client = None
if OPENAI_AVAILABLE and OPENAI_API_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception as e:
        print(f"Warning: Could not initialize OpenAI client: {e}")

# Directory for storing recommendations
RECOMMENDATIONS_DIR = "recommendations"
# Directory for review documentation files
DOCS_DIR = "docs"

# Sub-component definitions for each main component
COMPONENT_SUBCOMPONENTS = {
    "code_quality": [
        "Code Structure & Organization",
        "Code Readability & Maintainability",
        "Code Complexity & Performance",
        "Best Practices & Patterns",
        "Error Handling"
    ],
    "logging": [
        "Logging Coverage",
        "Log Levels & Severity",
        "Log Message Quality",
        "Structured Logging",
        "Log Security & Privacy"
    ],
    "documentation": [
        "API Documentation",
        "Code Comments & Inline Docs",
        "README Completeness",
        "Architecture Documentation",
        "Usage Examples"
    ],
    "test_coverage": [
        "Unit Test Coverage",
        "Integration Test Coverage",
        "Test Quality & Maintainability",
        "Edge Cases & Error Scenarios",
        "Test Documentation"
    ],
    "qa_remarks": [
        "Functional Testing",
        "Performance Testing",
        "Compatibility Testing",
        "User Acceptance Testing",
        "Bug Resolution"
    ],
    "security": [
        "Vulnerability Assessment",
        "Authentication & Authorization",
        "Data Protection & Encryption",
        "Dependency Security",
        "Security Best Practices"
    ]
}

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
    sub_component = recommendation_data.get("sub_component", "")
    timestamp = recommendation_data.get("timestamp", datetime.now().isoformat())
    
    # Create filename based on version and component
    safe_component = component.lower().replace(" ", "_")
    filename = f"{version_id}_{safe_component}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filepath = os.path.join(RECOMMENDATIONS_DIR, filename)
    
    # Format recommendation content
    content = f"""# Recommendation

## Version Information
- **Version ID:** {version_id}
- **Component:** {component}
"""
    
    if sub_component:
        content += f"- **Sub-Component:** {sub_component}\n"
    
    content += f"- **Date:** {timestamp}\n"
    
    # Check if there are selected comments
    selected_comments = recommendation_data.get("selected_comments", [])
    mandatory_comments = []
    important_comments = []
    normal_comments = []
    has_mandatory = False
    
    if selected_comments:
        mandatory_comments = [c for c in selected_comments if c.get("priority") == "mandatory"]
        important_comments = [c for c in selected_comments if c.get("priority") == "important"]
        normal_comments = [c for c in selected_comments if c.get("priority") == "normal"]
        has_mandatory = len(mandatory_comments) > 0
        
        if has_mandatory:
            content += f"- **Status:** 🔴 MANDATORY (Blocks Release)\n"
        elif important_comments:
            content += f"- **Status:** ⚠️ IMPORTANT (Can be done later)\n"
        else:
            content += f"- **Status:** 💡 NORMAL\n"
        
        content += f"""
## Selected AI-Recommended Comments

### 🔴 Mandatory Comments (Must be resolved before release)
"""
        if mandatory_comments:
            for idx, comment_data in enumerate(mandatory_comments, 1):
                content += f"{idx}. {comment_data.get('comment', '')}\n"
                if comment_data.get('sub_component'):
                    content += f"   - *Sub-Component: {comment_data['sub_component']}*\n"
        else:
            content += "- None\n"
        
        content += f"""
### ⚠️ Important Comments (Can be done later)
"""
        if important_comments:
            for idx, comment_data in enumerate(important_comments, 1):
                content += f"{idx}. {comment_data.get('comment', '')}\n"
                if comment_data.get('sub_component'):
                    content += f"   - *Sub-Component: {comment_data['sub_component']}*\n"
        else:
            content += "- None\n"
        
        content += f"""
### 💡 Normal Comments
"""
        if normal_comments:
            for idx, comment_data in enumerate(normal_comments, 1):
                content += f"{idx}. {comment_data.get('comment', '')}\n"
                if comment_data.get('sub_component'):
                    content += f"   - *Sub-Component: {comment_data['sub_component']}*\n"
        else:
            content += "- None\n"
    else:
        # Legacy format for manual comments
        has_mandatory = recommendation_data.get("is_mandatory", False)
        content += f"- **Status:** {'🔴 MANDATORY' if has_mandatory else '💡 NORMAL'}\n"
        content += f"""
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
    
    if has_mandatory:
        content += f"""
## Next Steps
This recommendation has been marked as **MANDATORY** and must be completed before moving to the developer stage.
"""
    else:
        content += f"""
## Next Steps
Please review and address these recommendations as appropriate.
"""
    
    content += f"""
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

def read_review_documentation(version_id, component_key):
    """
    Read review documentation file for a specific component and version
    Expected file path: docs/{version_id}/{component_key}.md
    """
    # Try different possible file paths
    possible_paths = [
        os.path.join(DOCS_DIR, version_id, f"{component_key}.md"),
        os.path.join(DOCS_DIR, version_id, f"{component_key}_review.md"),
        os.path.join(DOCS_DIR, f"{version_id}_{component_key}.md"),
    ]
    
    for filepath in possible_paths:
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                print(f"Error reading file {filepath}: {e}")
    
    return None

def get_component_breakdown_from_llm(version_id, component_name, component_key, review_doc):
    """
    Use OpenAI LLM to analyze review documentation and generate score breakdown
    Returns a dictionary with overall score and sub-component scores
    """
    if not openai_client:
        # Return placeholder data if OpenAI is not configured
        return get_placeholder_breakdown(component_key)
    
    subcomponents = COMPONENT_SUBCOMPONENTS.get(component_key, [])
    
    # Create prompt for LLM
    prompt = f"""You are a senior code reviewer analyzing {component_name} for version {version_id}.

Review Documentation:
{review_doc[:4000]}  # Limit to avoid token limits

Please analyze this documentation and provide:
1. An overall score (0-100) for {component_name}
2. Individual scores (0-100) for each of these sub-components:
{chr(10).join(f"- {sub}" for sub in subcomponents)}
3. Brief justification (1-2 sentences) for each sub-component score
4. 2-3 recommended manager comments for each sub-component (actionable, specific feedback)
5. Component-wise review analysis (2-3 sentences summarizing the overall component assessment)

Return your response as a JSON object with this exact structure:
{{
    "overall_score": <number>,
    "subcomponents": [
        {{
            "name": "<sub-component name>",
            "score": <number>,
            "justification": "<brief explanation>",
            "recommended_comments": [
                "<actionable comment 1>",
                "<actionable comment 2>",
                "<actionable comment 3>"
            ]
        }},
        ...
    ],
    "manager_comments": "<component-wise review analysis>"
}}"""

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",  # Using cheaper model, can switch to gpt-4 for better results
            messages=[
                {"role": "system", "content": "You are an expert code reviewer. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
        
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        # Return placeholder data on error
        return get_placeholder_breakdown(component_key)

def get_placeholder_breakdown(component_key):
    """Return placeholder breakdown when LLM is not available or fails"""
    subcomponents = COMPONENT_SUBCOMPONENTS.get(component_key, [])
    
    # Generate placeholder scores (will be replaced with actual LLM scores)
    placeholder_scores = {
        "code_quality": [90, 85, 88, 87, 90],
        "logging": [75, 70, 75, 80, 70],
        "documentation": [85, 80, 82, 80, 85],
        "test_coverage": [92, 88, 90, 90, 88],
        "qa_remarks": [80, 75, 78, 75, 80],
        "security": [88, 85, 87, 85, 88]
    }
    
    scores = placeholder_scores.get(component_key, [80] * len(subcomponents))
    overall = int(sum(scores) / len(scores)) if scores else 80
    
    breakdown = {
        "overall_score": overall,
        "subcomponents": [
            {
                "name": sub,
                "score": scores[i] if i < len(scores) else 80,
                "justification": f"Placeholder justification for {sub}. Replace with actual LLM analysis.",
                "recommended_comments": [
                    f"Review and improve {sub.lower()} implementation",
                    f"Add more comprehensive coverage for {sub.lower()}",
                    f"Consider best practices for {sub.lower()}"
                ]
            }
            for i, sub in enumerate(subcomponents)
        ],
        "manager_comments": "Placeholder component-wise review analysis. Enable OpenAI integration for actual analysis."
    }
    
    return breakdown

def get_component_breakdown(version_id, component_key, component_name):
    """
    Get detailed breakdown of component score with sub-components
    This function reads the review doc and calls LLM for analysis
    """
    # Try to read review documentation
    review_doc = read_review_documentation(version_id, component_key)
    
    if review_doc:
        # Use LLM to analyze and generate breakdown
        breakdown = get_component_breakdown_from_llm(version_id, component_name, component_key, review_doc)
    else:
        # If no documentation found, return placeholder
        breakdown = get_placeholder_breakdown(component_key)
        breakdown["note"] = f"No review documentation found for {component_name}. Expected file: docs/{version_id}/{component_key}.md"
    
    return breakdown

