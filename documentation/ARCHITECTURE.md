# DocuGen Studio - Architecture Documentation

## Overview
DocuGen Studio has been restructured with a modular architecture using YAML configuration, utility modules, and a clean separation of concerns.

## Project Structure

```
manager_review/
├── app.py                 # Main Streamlit application
├── config.yaml            # Application configuration
├── backend/               # Backend modules
│   ├── __init__.py       # Backend exports
│   ├── config.py         # Configuration and directories
│   ├── documentation.py  # Documentation generation
│   ├── quality.py        # Quality analysis
│   ├── standards.py      # Prompt standards management
│   └── comments.py       # Review comments
├── utils/                 # Utility modules
│   ├── __init__.py       # Utility exports
│   ├── config_loader.py   # YAML config loader
│   ├── llm_manager.py     # LLM client manager
│   └── quality_analyzer.py # Quality scoring engine
├── utils/
│   └── oci_llm.py        # OCI GenAI integration
└── requirements.txt      # Python dependencies
```

## Key Components

### 1. Configuration System (`config.yaml` + `utils/config_loader.py`)
- Centralized YAML-based configuration
- Supports dot-notation access (e.g., `config.get('llm.oci.enabled')`)
- Environment variable fallbacks
- Easy to modify without code changes

### 2. LLM Manager (`utils/llm_manager.py`)
- Unified interface for multiple LLM providers
- Supports LiteLLM (OpenAI, Gemini, etc.)
- OCI GenAI integration with fallback
- Automatic provider selection based on configuration

### 3. Quality Analyzer (`utils/quality_analyzer.py`)
- Categorical rating system (Excellent/Good/Fair/Poor/Incomplete)
- Sub-component scoring:
  - Completeness: Section coverage
  - Quality: Writing and structure
  - Accuracy: Codebase alignment
  - Usability: Practical value
- Detailed breakdowns and recommendations

### 4. Backend Modules
- **config.py**: Directory management and constants
- **documentation.py**: Document generation using LLM
- **quality.py**: Quality analysis wrappers
- **standards.py**: Prompt standards management
- **comments.py**: Review comments storage

### 5. Frontend (`app.py`)
- Default landing page: Stage 2 (Unified View)
- Progressive disclosure: Empty state when no docs
- Quality ratings displayed throughout
- Sub-component scoring details
- Quality-based filtering

## Configuration

### LLM Configuration
```yaml
llm:
  model_name: "openai/gpt-4o-mini"  # LiteLLM model (default)
  oci:
    enabled: false
    model_id: "cohere.command-r-plus"
    endpoint: ""  # or use OCI_GENAI_ENDPOINT env var
    compartment_id: ""  # or use OCI_COMPARTMENT_ID env var
```

### Quality Scoring
```yaml
quality:
  thresholds:
    excellent: 0.85
    good: 0.70
    fair: 0.50
    poor: 0.30
  weights:
    completeness: 0.30
    quality: 0.25
    accuracy: 0.25
    usability: 0.20
```

## Features Implemented

### Phase 1 Features ✅
- ✅ Default landing page (Stage 2) with progressive disclosure
- ✅ Document rating system (categorical)
- ✅ Sub-component scoring (Completeness, Quality, Accuracy, Usability)
- ✅ Rating display in unified view
- ✅ "Show More Details" expandable panel
- ✅ Basic quality analysis engine
- ✅ Empty state handling

### LLM Integration
- ✅ Configurable LLM provider (LiteLLM)
- ✅ OCI GenAI support with automatic fallback
- ✅ Environment variable configuration
- ✅ Model selection via config

## Usage

### Setting up LLM

1. **Using LiteLLM (OpenAI, Gemini, etc.)**:
   ```bash
   export LITELLM_MODEL="openai/gpt-4o-mini"  # or openai/gpt-4, gemini/gemini-2.0-flash-001
   export OPENAI_API_KEY="your-key"     # or GEMINI_API_KEY
   ```

2. **Using OCI GenAI**:
   ```yaml
   # In config.yaml
   llm:
     oci:
       enabled: true
       model_id: "cohere.command-r-plus"
   ```
   ```bash
   export OCI_GENAI_ENDPOINT="https://..."
   export OCI_COMPARTMENT_ID="ocid1..."
   export OCI_MODEL_ID="cohere.command-r-plus"
   ```

### Running the Application
```bash
streamlit run app.py
```

## Code Organization Principles

1. **Separation of Concerns**: Each module has a single responsibility
2. **Configuration-Driven**: Behavior controlled via YAML config
3. **Modular Design**: Easy to extend and maintain
4. **Utility Functions**: Reusable helper functions in `utils/`
5. **Type Hints**: Better code documentation and IDE support

## Future Enhancements

- Advanced quality analysis (codebase alignment, structure validation)
- Quality-based filtering and sorting
- Comparison and historical tracking
- Smart recommendations system
- Enhanced visualizations
- Export and reporting
