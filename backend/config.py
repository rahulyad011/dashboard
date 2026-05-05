"""
Backend configuration and directory management
"""
import os
from utils.config_loader import get_config

config = get_config()

# Directory configuration
DOCS_DIR = config.get('directories.docs', 'docs')
UPLOADS_DIR = config.get('directories.uploads', 'uploads')
PROMPTS_DIR = config.get('directories.prompts', 'prompts')
RECOMMENDATIONS_DIR = config.get('directories.recommendations', 'recommendations')

# Default documentation types
DEFAULT_DOC_TYPES = config.get('documentation.default_types', [
    "readme",
    "codeflow",
    "architecture",
    "api_documentation",
    "setup_guide"
])


def ensure_directories():
    """Ensure all required directories exist"""
    for directory in [DOCS_DIR, UPLOADS_DIR, PROMPTS_DIR, RECOMMENDATIONS_DIR]:
        if not os.path.exists(directory):
            os.makedirs(directory)


def get_docs_dir() -> str:
    """Get documentation directory path"""
    return DOCS_DIR


def get_uploads_dir() -> str:
    """Get uploads directory path"""
    return UPLOADS_DIR


def get_prompts_dir() -> str:
    """Get prompts directory path"""
    return PROMPTS_DIR


def get_recommendations_dir() -> str:
    """Get recommendations directory path"""
    return RECOMMENDATIONS_DIR
