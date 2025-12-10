"""
Quality analysis and scoring for documentation
"""
from typing import Dict, List, Any, Optional
from utils.quality_analyzer import QualityAnalyzer


_quality_analyzer = QualityAnalyzer()


def analyze_document_quality(
    document_path: str,
    doc_type: str,
    codebase_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Analyze document quality and return rating and scores
    
    Args:
        document_path: Path to the document file
        doc_type: Type of document (readme, codeflow, etc.)
        codebase_path: Optional path to codebase for accuracy checking
    
    Returns:
        Dictionary with rating, scores, and breakdown
    """
    return _quality_analyzer.analyze_document(document_path, doc_type, codebase_path)


def get_session_quality_summary(session_files: List[Dict[str, Any]], codebase_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Get quality summary for a documentation session
    
    Args:
        session_files: List of file info dictionaries
        codebase_path: Optional path to codebase
    
    Returns:
        Dictionary with aggregated quality metrics
    """
    ratings = []
    scores = {
        'completeness': [],
        'quality': [],
        'accuracy': [],
        'usability': []
    }
    
    for file_info in session_files:
        analysis = analyze_document_quality(
            file_info['path'],
            file_info['type'],
            codebase_path
        )
        ratings.append(analysis['rating'])
        scores['completeness'].append(analysis['scores']['completeness'])
        scores['quality'].append(analysis['scores']['quality'])
        scores['accuracy'].append(analysis['scores']['accuracy'])
        scores['usability'].append(analysis['scores']['usability'])
    
    # Calculate averages
    avg_scores = {
        key: sum(values) / len(values) if values else 0.0
        for key, values in scores.items()
    }
    
    # Count ratings
    rating_counts = {
        'excellent': ratings.count('excellent'),
        'good': ratings.count('good'),
        'fair': ratings.count('fair'),
        'poor': ratings.count('poor'),
        'incomplete': ratings.count('incomplete')
    }
    
    # Determine overall rating
    overall_score = sum(avg_scores.values()) / len(avg_scores) if avg_scores else 0.0
    overall_rating = _quality_analyzer._score_to_rating(overall_score)
    
    return {
        'overall_rating': overall_rating,
        'overall_score': overall_score,
        'average_scores': avg_scores,
        'rating_distribution': rating_counts,
        'total_documents': len(session_files)
    }
