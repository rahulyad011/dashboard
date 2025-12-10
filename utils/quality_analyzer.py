"""
Quality Analyzer - Analyzes documentation quality and provides scoring
"""
import re
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from utils.config_loader import get_config


class QualityAnalyzer:
    """Analyzes documentation quality and provides categorical ratings"""
    
    RATING_LEVELS = {
        'excellent': '🟢',
        'good': '🟡',
        'fair': '🟠',
        'poor': '🔴',
        'incomplete': '⚪'
    }
    
    def __init__(self):
        self.config = get_config()
        self.thresholds = self.config.get('quality.thresholds', {})
        self.weights = self.config.get('quality.weights', {})
        self.required_sections = self.config.get('documentation.required_sections', {})
    
    def analyze_document(self, document_path: str, doc_type: str, codebase_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze a single document and return quality scores
        
        Args:
            document_path: Path to the document file
            doc_type: Type of document (readme, codeflow, etc.)
            codebase_path: Optional path to codebase for accuracy checking
        
        Returns:
            Dictionary with rating, scores, and breakdown
        """
        if not os.path.exists(document_path):
            return self._create_incomplete_rating("Document file not found")
        
        with open(document_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Calculate sub-component scores
        completeness_score = self._score_completeness(content, doc_type)
        quality_score = self._score_quality(content)
        accuracy_score = self._score_accuracy(content, codebase_path) if codebase_path else 0.5  # Default if no codebase
        usability_score = self._score_usability(content, doc_type)
        
        # Calculate weighted overall score
        weights = self.weights
        overall_score = (
            completeness_score * weights.get('completeness', 0.30) +
            quality_score * weights.get('quality', 0.25) +
            accuracy_score * weights.get('accuracy', 0.25) +
            usability_score * weights.get('usability', 0.20)
        )
        
        # Determine categorical rating
        rating = self._score_to_rating(overall_score)
        
        # Create detailed breakdown
        breakdown = {
            'completeness': {
                'score': completeness_score,
                'details': self._get_completeness_details(content, doc_type)
            },
            'quality': {
                'score': quality_score,
                'details': self._get_quality_details(content)
            },
            'accuracy': {
                'score': accuracy_score,
                'details': self._get_accuracy_details(content, codebase_path) if codebase_path else {'note': 'Codebase path not provided'}
            },
            'usability': {
                'score': usability_score,
                'details': self._get_usability_details(content, doc_type)
            }
        }
        
        return {
            'rating': rating,
            'rating_icon': self.RATING_LEVELS.get(rating, '⚪'),
            'overall_score': overall_score,
            'scores': {
                'completeness': completeness_score,
                'quality': quality_score,
                'accuracy': accuracy_score,
                'usability': usability_score
            },
            'breakdown': breakdown,
            'recommendations': self._generate_recommendations(breakdown, doc_type)
        }
    
    def _score_to_rating(self, score: float) -> str:
        """Convert numeric score to categorical rating"""
        if score >= self.thresholds.get('excellent', 0.85):
            return 'excellent'
        elif score >= self.thresholds.get('good', 0.70):
            return 'good'
        elif score >= self.thresholds.get('fair', 0.50):
            return 'fair'
        elif score >= self.thresholds.get('poor', 0.30):
            return 'poor'
        else:
            return 'incomplete'
    
    def _score_completeness(self, content: str, doc_type: str) -> float:
        """Score completeness based on required sections"""
        required = self.required_sections.get(doc_type, [])
        if not required:
            return 0.5  # Default if no requirements defined
        
        found_sections = []
        missing_sections = []
        
        # Check for section presence (case-insensitive)
        content_lower = content.lower()
        for section in required:
            # Check for section heading (markdown format)
            patterns = [
                rf'^#+\s+{re.escape(section)}\s*$',  # Exact heading
                rf'^#+\s+.*{re.escape(section)}.*$',  # Heading containing section name
                rf'{re.escape(section)}',  # Any mention
            ]
            
            found = False
            for pattern in patterns:
                if re.search(pattern, content_lower, re.MULTILINE | re.IGNORECASE):
                    found = True
                    break
            
            if found:
                found_sections.append(section)
            else:
                missing_sections.append(section)
        
        # Calculate score
        if len(required) == 0:
            return 1.0
        
        base_score = len(found_sections) / len(required)
        
        # Bonus for section completeness (check if sections have content)
        completeness_bonus = 0.0
        for section in found_sections:
            # Simple check: section should have at least 50 characters after heading
            section_pattern = rf'^#+\s+.*{re.escape(section)}.*$'
            match = re.search(section_pattern, content_lower, re.MULTILINE | re.IGNORECASE)
            if match:
                section_start = match.end()
                # Find next heading or end of content
                next_heading = re.search(r'^#+\s+', content[section_start:], re.MULTILINE)
                section_end = section_start + (next_heading.start() if next_heading else len(content) - section_start)
                section_content = content[section_start:section_end].strip()
                if len(section_content) > 50:
                    completeness_bonus += 0.1
        
        return min(1.0, base_score + completeness_bonus / len(required))
    
    def _score_quality(self, content: str) -> float:
        """Score writing and structure quality"""
        scores = []
        
        # Clarity: Check for clear language (simple heuristics)
        # - Good: Proper sentence structure, varied vocabulary
        # - Bad: Too many technical terms without explanation, run-on sentences
        sentences = re.split(r'[.!?]+', content)
        avg_sentence_length = sum(len(s.split()) for s in sentences if s.strip()) / max(len(sentences), 1)
        clarity_score = 1.0 - min(0.5, abs(avg_sentence_length - 15) / 30)  # Optimal around 15 words
        scores.append(clarity_score * 0.30)
        
        # Structure: Check heading hierarchy and organization
        headings = re.findall(r'^(#+)\s+(.+)$', content, re.MULTILINE)
        if headings:
            # Check for proper hierarchy (h1 -> h2 -> h3, etc.)
            prev_level = 0
            structure_issues = 0
            for level, _ in headings:
                level_num = len(level)
                if level_num > prev_level + 1:
                    structure_issues += 1
                prev_level = level_num
            structure_score = max(0, 1.0 - (structure_issues / max(len(headings), 1)) * 0.5)
        else:
            structure_score = 0.3  # No headings is bad
        scores.append(structure_score * 0.25)
        
        # Code Examples: Check for code blocks
        code_blocks = len(re.findall(r'```', content))
        code_examples_score = min(1.0, code_blocks / 3.0)  # At least 3 code blocks is good
        scores.append(code_examples_score * 0.25)
        
        # Formatting: Check markdown formatting
        formatting_score = 0.5  # Base score
        if re.search(r'\*\*.*\*\*', content):  # Bold text
            formatting_score += 0.1
        if re.search(r'`.*`', content):  # Inline code
            formatting_score += 0.1
        if re.search(r'^\s*[-*+]\s+', content, re.MULTILINE):  # Lists
            formatting_score += 0.1
        if re.search(r'^\s*\d+\.\s+', content, re.MULTILINE):  # Numbered lists
            formatting_score += 0.1
        formatting_score = min(1.0, formatting_score)
        scores.append(formatting_score * 0.20)
        
        return sum(scores)
    
    def _score_accuracy(self, content: str, codebase_path: Optional[str]) -> float:
        """Score accuracy based on codebase alignment"""
        if not codebase_path or not os.path.exists(codebase_path):
            return 0.5  # Can't verify without codebase
        
        score = 0.5  # Base score
        
        # Check for file references
        file_refs = re.findall(r'`([^`]+\.(py|js|ts|java|go|rs|rb))`', content)
        valid_refs = 0
        for ref, _ in file_refs:
            ref_path = os.path.join(codebase_path, ref)
            if os.path.exists(ref_path):
                valid_refs += 1
        
        if file_refs:
            score += (valid_refs / len(file_refs)) * 0.3
        
        # Check for function/class references (simple heuristic)
        function_refs = re.findall(r'`([a-zA-Z_][a-zA-Z0-9_]*\(\))`', content)
        if function_refs:
            score += 0.2  # Bonus for function references
        
        return min(1.0, score)
    
    def _score_usability(self, content: str, doc_type: str) -> float:
        """Score usability and practical value"""
        scores = []
        
        # Actionable: Check for action verbs and clear instructions
        action_words = ['install', 'run', 'configure', 'setup', 'use', 'execute', 'create', 'add']
        action_count = sum(1 for word in action_words if word in content.lower())
        actionable_score = min(1.0, action_count / 5.0)
        scores.append(actionable_score * 0.30)
        
        # Examples: Check for example sections or usage examples
        example_indicators = ['example', 'usage', 'sample', 'demo', 'tutorial']
        has_examples = any(indicator in content.lower() for indicator in example_indicators)
        examples_score = 1.0 if has_examples else 0.3
        scores.append(examples_score * 0.25)
        
        # Troubleshooting: Check for troubleshooting section
        troubleshooting_indicators = ['troubleshoot', 'trouble', 'issue', 'problem', 'error', 'fix', 'solution']
        has_troubleshooting = any(indicator in content.lower() for indicator in troubleshooting_indicators)
        troubleshooting_score = 1.0 if has_troubleshooting else 0.2
        scores.append(troubleshooting_score * 0.25)
        
        # Navigation: Check for table of contents or clear structure
        has_toc = bool(re.search(r'^#+\s+(table of contents|contents|toc)', content, re.MULTILINE | re.IGNORECASE))
        has_structure = len(re.findall(r'^#+\s+', content, re.MULTILINE)) >= 3
        navigation_score = 1.0 if (has_toc or has_structure) else 0.4
        scores.append(navigation_score * 0.20)
        
        return sum(scores)
    
    def _get_completeness_details(self, content: str, doc_type: str) -> Dict[str, Any]:
        """Get detailed completeness breakdown"""
        required = self.required_sections.get(doc_type, [])
        found = []
        missing = []
        
        content_lower = content.lower()
        for section in required:
            if re.search(rf'{re.escape(section)}', content_lower, re.IGNORECASE):
                found.append(section)
            else:
                missing.append(section)
        
        return {
            'required_sections': required,
            'found_sections': found,
            'missing_sections': missing,
            'coverage': f"{len(found)}/{len(required)}" if required else "N/A"
        }
    
    def _get_quality_details(self, content: str) -> Dict[str, Any]:
        """Get detailed quality breakdown"""
        code_blocks = len(re.findall(r'```', content)) // 2
        headings = len(re.findall(r'^#+\s+', content, re.MULTILINE))
        
        return {
            'code_examples_count': code_blocks,
            'headings_count': headings,
            'has_formatting': bool(re.search(r'(\*\*|`|\[.*\]\(.*\))', content))
        }
    
    def _get_accuracy_details(self, content: str, codebase_path: Optional[str]) -> Dict[str, Any]:
        """Get detailed accuracy breakdown"""
        file_refs = re.findall(r'`([^`]+\.(py|js|ts|java|go|rs|rb))`', content)
        valid_refs = 0
        
        if codebase_path and os.path.exists(codebase_path):
            for ref, _ in file_refs:
                if os.path.exists(os.path.join(codebase_path, ref)):
                    valid_refs += 1
        
        return {
            'file_references': len(file_refs),
            'valid_references': valid_refs,
            'reference_accuracy': f"{valid_refs}/{len(file_refs)}" if file_refs else "N/A"
        }
    
    def _get_usability_details(self, content: str, doc_type: str) -> Dict[str, Any]:
        """Get detailed usability breakdown"""
        has_examples = any(word in content.lower() for word in ['example', 'usage', 'sample'])
        has_troubleshooting = any(word in content.lower() for word in ['troubleshoot', 'issue', 'problem', 'error'])
        has_toc = bool(re.search(r'^#+\s+(table of contents|contents|toc)', content, re.MULTILINE | re.IGNORECASE))
        
        return {
            'has_examples': has_examples,
            'has_troubleshooting': has_troubleshooting,
            'has_table_of_contents': has_toc
        }
    
    def _generate_recommendations(self, breakdown: Dict[str, Any], doc_type: str) -> List[str]:
        """Generate improvement recommendations based on scores"""
        recommendations = []
        
        # Completeness recommendations
        completeness = breakdown['completeness']
        if completeness['score'] < 0.7:
            missing = completeness['details'].get('missing_sections', [])
            if missing:
                recommendations.append(f"Add missing sections: {', '.join(missing)}")
        
        # Quality recommendations
        quality = breakdown['quality']
        if quality['score'] < 0.7:
            details = quality['details']
            if details.get('code_examples_count', 0) < 2:
                recommendations.append("Add more code examples to improve clarity")
            if details.get('headings_count', 0) < 3:
                recommendations.append("Improve document structure with more headings")
        
        # Usability recommendations
        usability = breakdown['usability']
        if usability['score'] < 0.7:
            details = usability['details']
            if not details.get('has_examples'):
                recommendations.append("Add usage examples to improve usability")
            if not details.get('has_troubleshooting'):
                recommendations.append("Add troubleshooting section for common issues")
        
        return recommendations
    
    def _create_incomplete_rating(self, reason: str) -> Dict[str, Any]:
        """Create rating for incomplete documents"""
        return {
            'rating': 'incomplete',
            'rating_icon': '⚪',
            'overall_score': 0.0,
            'scores': {
                'completeness': 0.0,
                'quality': 0.0,
                'accuracy': 0.0,
                'usability': 0.0
            },
            'breakdown': {
                'completeness': {'details': {'error': reason}},
                'quality': {'details': {}},
                'accuracy': {'details': {}},
                'usability': {'details': {}}
            },
            'recommendations': [reason]
        }
