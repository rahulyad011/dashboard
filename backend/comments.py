"""
Review comments and suggestions management
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from backend.config import ensure_directories, get_recommendations_dir
from utils.llm_manager import get_llm_manager


def generate_ai_recommendations(quality_analysis: Dict[str, Any], doc_type: str, doc_path: str) -> List[Dict[str, Any]]:
    """
    Generate AI-powered review recommendations based on quality analysis
    
    Args:
        quality_analysis: Quality analysis result from analyze_document_quality
        doc_type: Type of document
        doc_path: Path to the document
    
    Returns:
        List of recommendation dictionaries with text, priority, and category
    """
    recommendations = []
    breakdown = quality_analysis.get('breakdown', {})
    scores = quality_analysis.get('scores', {})
    rating = quality_analysis.get('rating', 'unknown')
    
    # Generate recommendations based on low scores
    if scores.get('completeness', 1.0) < 0.7:
        completeness_details = breakdown.get('completeness', {}).get('details', {})
        missing = completeness_details.get('missing_sections', [])
        if missing:
            recommendations.append({
                "text": f"Add missing sections: {', '.join(missing)}",
                "priority": "mandatory" if scores.get('completeness', 1.0) < 0.5 else "important",
                "category": "completeness",
                "source": "ai"
            })
    
    if scores.get('quality', 1.0) < 0.7:
        quality_details = breakdown.get('quality', {}).get('details', {})
        if quality_details.get('code_examples_count', 0) < 2:
            recommendations.append({
                "text": "Add more code examples to improve clarity and usability",
                "priority": "important",
                "category": "quality",
                "source": "ai"
            })
        if quality_details.get('headings_count', 0) < 3:
            recommendations.append({
                "text": "Improve document structure with more headings and better organization",
                "priority": "important",
                "category": "quality",
                "source": "ai"
            })
    
    if scores.get('usability', 1.0) < 0.7:
        usability_details = breakdown.get('usability', {}).get('details', {})
        if not usability_details.get('has_examples'):
            recommendations.append({
                "text": "Add usage examples to help users understand how to use the documented features",
                "priority": "important",
                "category": "usability",
                "source": "ai"
            })
        if not usability_details.get('has_troubleshooting'):
            recommendations.append({
                "text": "Add a troubleshooting section to address common issues users might encounter",
                "priority": "important",
                "category": "usability",
                "source": "ai"
            })
    
    if scores.get('accuracy', 1.0) < 0.7:
        accuracy_details = breakdown.get('accuracy', {}).get('details', {})
        valid_refs = accuracy_details.get('valid_references', 0)
        total_refs = accuracy_details.get('file_references', 0)
        if total_refs > 0 and valid_refs < total_refs:
            recommendations.append({
                "text": f"Fix invalid file references ({valid_refs}/{total_refs} are valid). Verify all code references point to existing files.",
                "priority": "mandatory",
                "category": "accuracy",
                "source": "ai"
            })
    
    # Use LLM to generate additional contextual recommendations if available
    llm_manager = get_llm_manager()
    if llm_manager.is_available() and rating in ['poor', 'incomplete']:
        try:
            prompt = f"""
Based on the following quality analysis for a {doc_type} document, generate 2-3 specific, actionable review recommendations.

Quality Analysis:
- Overall Rating: {rating}
- Completeness Score: {scores.get('completeness', 0):.1%}
- Quality Score: {scores.get('quality', 0):.1%}
- Accuracy Score: {scores.get('accuracy', 0):.1%}
- Usability Score: {scores.get('usability', 0):.1%}

Issues Found:
{chr(10).join(quality_analysis.get('recommendations', []))}

Generate 2-3 specific, actionable recommendations. Format each as a single line starting with "RECOMMENDATION:" followed by the recommendation text.
"""
            llm_response = llm_manager.generate_text(
                prompt=prompt,
                system_prompt="You are a documentation review expert. Generate specific, actionable recommendations.",
                max_tokens=300
            )
            
            # Parse LLM recommendations
            for line in llm_response.split('\n'):
                if line.strip().startswith('RECOMMENDATION:'):
                    rec_text = line.replace('RECOMMENDATION:', '').strip()
                    if rec_text:
                        recommendations.append({
                            "text": rec_text,
                            "priority": "important",
                            "category": "general",
                            "source": "ai_llm"
                        })
        except Exception as e:
            print(f"Error generating LLM recommendations: {e}")
    
    return recommendations


def get_review_comments(session_id: str) -> Dict[str, Any]:
    """Get review comments for a documentation session"""
    ensure_directories()
    comments_file = os.path.join(get_recommendations_dir(), f"{session_id}_comments.json")
    
    if os.path.exists(comments_file):
        with open(comments_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {
        "session_id": session_id,
        "selected_recommendations": [],
        "additional_comments": [],
        "status": "pending",  # pending, approved, rejected, in_development
        "approved_at": None,
        "approved_by": None
    }


def save_review_comments(session_id: str, comments_data: Dict[str, Any]) -> str:
    """Save review comments for a documentation session"""
    ensure_directories()
    comments_file = os.path.join(get_recommendations_dir(), f"{session_id}_comments.json")
    
    comments_data["last_updated"] = datetime.now().isoformat()
    
    with open(comments_file, 'w', encoding='utf-8') as f:
        json.dump(comments_data, f, indent=2, ensure_ascii=False)
    
    return comments_file
