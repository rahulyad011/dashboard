"""
Backend module for Documentation Review Dashboard
Restructured into modular components
"""
from backend.config import (
    ensure_directories,
    get_docs_dir,
    get_uploads_dir,
    get_prompts_dir,
    get_recommendations_dir,
    DEFAULT_DOC_TYPES
)
from backend.documentation import (
    trigger_documentation_generation,
    get_generated_documentation_sessions,
    get_unified_documentation_view,
    check_existing_documentation
)
from backend.quality import (
    analyze_document_quality,
    get_session_quality_summary
)
from backend.standards import (
    get_cline_prompt_standards,
    save_cline_prompt_standards
)
from backend.comments import (
    get_review_comments,
    save_review_comments,
    generate_ai_recommendations
)

__all__ = [
    # Config
    'ensure_directories',
    'get_docs_dir',
    'get_uploads_dir',
    'get_prompts_dir',
    'get_recommendations_dir',
    'DEFAULT_DOC_TYPES',
    # Documentation
    'trigger_documentation_generation',
    'get_generated_documentation_sessions',
    'get_unified_documentation_view',
    'check_existing_documentation',
    # Quality
    'analyze_document_quality',
    'get_session_quality_summary',
    # Standards
    'get_cline_prompt_standards',
    'save_cline_prompt_standards',
    # Comments
    'get_review_comments',
    'save_review_comments',
    'generate_ai_recommendations'
]
