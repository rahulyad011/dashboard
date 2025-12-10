"""
Cline prompt standards and rules management
"""
import json
import os
from datetime import datetime
from typing import Dict, Any
from backend.config import ensure_directories, get_prompts_dir
from utils.config_loader import get_config


def get_cline_prompt_standards() -> Dict[str, Any]:
    """
    Get current cline prompt standards and rules
    Returns the prompt configuration
    """
    ensure_directories()
    prompt_file = os.path.join(get_prompts_dir(), "cline_standards.json")
    config = get_config()
    default_types = config.get('documentation.default_types', [])
    
    default_standards = {
        "version": "1.0",
        "last_updated": datetime.now().isoformat(),
        "rules": [
            "Generate comprehensive documentation",
            "Use clear and concise language",
            "Include code examples where applicable",
            "Follow markdown best practices",
            "Document all public APIs and functions"
        ],
        "prompts": {
            "readme": "Generate a comprehensive README.md file that includes installation instructions, usage examples, project structure, and contributing guidelines.",
            "codeflow": "Analyze the codebase and document the code flow, execution patterns, and component interactions.",
            "architecture": "Document the system architecture, including components, technology stack, and design patterns.",
            "api_documentation": "Generate complete API documentation with endpoints, request/response examples, and authentication details.",
            "setup_guide": "Create a detailed setup guide with prerequisites, installation steps, configuration, and troubleshooting."
        },
        "settings": {
            "include_code_examples": True,
            "include_diagrams": True,
            "detail_level": "comprehensive",
            "language": "en"
        }
    }
    
    # Initialize prompts for all default types
    for doc_type in default_types:
        if doc_type not in default_standards["prompts"]:
            default_standards["prompts"][doc_type] = f"Generate comprehensive {doc_type} documentation."
    
    if os.path.exists(prompt_file):
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                # Merge with defaults to ensure all types are present
                for doc_type in default_types:
                    if doc_type not in loaded.get("prompts", {}):
                        loaded.setdefault("prompts", {})[doc_type] = default_standards["prompts"][doc_type]
                return loaded
        except Exception as e:
            print(f"Error reading prompt standards: {e}")
            return default_standards
    else:
        # Create default file
        save_cline_prompt_standards(default_standards)
        return default_standards


def save_cline_prompt_standards(standards: Dict[str, Any]) -> str:
    """
    Save cline prompt standards and rules
    
    Args:
        standards: Dictionary containing prompt standards
    
    Returns:
        Path to saved file
    """
    ensure_directories()
    prompt_file = os.path.join(get_prompts_dir(), "cline_standards.json")
    
    # Update timestamp
    standards["last_updated"] = datetime.now().isoformat()
    
    with open(prompt_file, 'w', encoding='utf-8') as f:
        json.dump(standards, f, indent=2, ensure_ascii=False)
    
    return prompt_file
