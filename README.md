# DocuGen Studio

A Streamlit-based dashboard for generating, reviewing, and managing codebase documentation with AI-powered quality assessment and review workflows.

## Features

### 📁 Stage 1: Documentation Generation
- **Codebase Upload**: Upload your codebase folder or provide a path
- **LLM Integration**: Generate documentation using OpenAI, Gemini, or OCI GenAI
- **Smart Detection**: Automatically detects existing documentation and suggests git diff mode
- **Multiple Doc Types**: Generate readme, codeflow, architecture, API docs, and setup guides
- **File Management**: View and download generated documentation files

### 📊 Unified View
- **File Selection**: Select documentation files from previous generations
- **View Modes**: Choose between concise, detailed, or original file view
- **Unified Overview**: Combine multiple documentation files into a single view
- **Export**: Download unified documentation as markdown

### 🔍 Review & Quality Assessment
- **Quality Scoring**: Automated quality analysis with categorical ratings (Excellent, Good, Fair, Poor, Incomplete)
- **Sub-Component Breakdown**: Detailed scoring for Completeness, Quality, Accuracy, and Usability
- **AI Recommendations**: AI-generated improvement suggestions
- **Review Comments**: Add and manage review comments with priority levels
- **Approval Workflow**: Review approval system with mandatory comment blocking

### ⚙️ Standards Management
- **Custom Prompts**: Edit prompts for different documentation types
- **Rules Management**: Define rules that should be followed
- **Settings Control**: Configure detail level, language, and other settings
- **Version Control**: Track changes to prompt standards

## Quick Start

### 1. Install Dependencies

Using UV (recommended):
```bash
uv sync
```

Or install UV first if needed:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Set Up Environment Variables

**For OpenAI:**
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

**For Gemini:**
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

**For OCI GenAI:**
```bash
export OCI_GENAI_ENDPOINT="https://inference.generativeai.us-chicago-1.oci.oraclecloud.com"
export OCI_COMPARTMENT_ID="ocid1.compartment.oc1..xxxxx"
export OCI_MODEL_ID="cohere.command-r-plus"
```

### 3. Configure LLM in config.yaml

Edit `config.yaml` to set your preferred LLM:

```yaml
llm:
  model_name: "openai/gpt-4o-mini"  # or "openai/gpt-4", "gemini/gemini-2.0-flash-001", etc.
  
  # For OCI GenAI:
  oci:
    enabled: true
    model_id: "cohere.command-r-plus"
```

### 4. Run the Application

```bash
uv run streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`.

## Installation

### Prerequisites
- Python 3.9 or higher (required for `langchain-oci`)
- [UV](https://github.com/astral-sh/uv) package manager (recommended)

### Installation Methods

**Method 1: UV sync (Recommended)**
```bash
uv sync
```
This installs all dependencies from `pyproject.toml`.

**Method 2: UV add (Add individual packages)**
```bash
uv add streamlit pyyaml litellm oci langchain-oci
```

**Method 3: Traditional pip (if UV not available)**
```bash
pip install -r requirements.txt
```

### Key Dependencies
- `streamlit` - Web framework
- `pyyaml` - YAML configuration parsing
- `litellm` - Multi-provider LLM support
- `oci` - OCI SDK (for OCI GenAI)
- `langchain-oci` - OCI GenAI LangChain integration

## Configuration

### LLM Configuration

The application supports multiple LLM providers through LiteLLM and OCI GenAI:

1. **LiteLLM Providers** (OpenAI, Gemini, etc.):
   - Set API key in environment variable
   - Configure model name in `config.yaml`:
     ```yaml
     llm:
       model_name: "openai/gpt-4o-mini"
     ```

2. **OCI GenAI**:
   - Set environment variables (see Quick Start)
   - Enable in `config.yaml`:
     ```yaml
     llm:
       oci:
         enabled: true
         model_id: "cohere.command-r-plus"
     ```
   - Ensure OCI config file exists at `~/.oci/config`

### Prompt Standards

Prompt standards are stored in `prompts/cline_standards.json` and can be edited through the UI in the Standards tab.

### Documentation Types

Default documentation types:
- `readme`: README.md file
- `codeflow`: Code flow documentation
- `architecture`: Architecture documentation
- `api_documentation`: API documentation
- `setup_guide`: Setup and installation guide

## Usage

### Stage 1: Generate Documentation

1. **Upload Codebase**: 
   - Upload a zip file containing your codebase, OR
   - Provide a local path to your codebase folder

2. **Select Documentation Types**:
   - Choose which types of documentation to generate

3. **Generate**:
   - Click "Generate Documentation" to trigger LLM-based generation
   - System will create documentation files based on your codebase

4. **Review Generated Files**:
   - View generated documentation files
   - Download individual files or preview content

### Unified View

1. **Select Session**: Choose a documentation generation session from the dropdown

2. **Select Files**: Check the documentation files you want to include in the unified view

3. **Choose View Mode**:
   - **Concise**: Shows summaries and key information
   - **Detailed**: Shows full content of all selected files
   - **Original**: Shows original file content

4. **Generate Unified View**: Click to create and view the unified documentation

5. **Download**: Export the unified view as a markdown file

### Review & Quality Assessment

1. **Select Session**: Choose a documentation session to review

2. **View Quality Scores**: 
   - See overall quality rating for each document
   - Click on score tiles to view sub-component breakdowns

3. **Review AI Recommendations**:
   - Select recommendations you want to include
   - Set priority (Important or Mandatory)

4. **Add Comments**:
   - Add custom review comments
   - Set priority levels

5. **Approve Review**:
   - Review all comments in the summary section
   - Approve or move to development stage
   - Mandatory comments block approval

### Standards Management

1. **View Current Standards**: Review existing prompt standards and rules

2. **Edit Rules**: Modify general rules that should be followed

3. **Customize Prompts**: Edit prompts for each documentation type

4. **Update Settings**: Configure detail level, language, and other generation settings

5. **Save**: Save changes to be used in future documentation generation

## Workflow

### Flow 1: No Documentation Exists
1. User uploads codebase folder
2. System detects no existing documentation
3. LLM generates documentation based on complete codebase
4. Generated files are displayed and can be reviewed

### Flow 2: Documentation Exists but Not for Recent Changes
1. User uploads codebase folder
2. System detects existing documentation
3. User enables "Generate docs only for recent changes (git diff)"
4. LLM generates documentation based on git diff of recent changes
5. New documentation files are created for the changes

## File Structure

```
manager_review/
├── app.py                      # Main Streamlit application
├── config.yaml                 # Configuration file
├── backend/                    # Backend package (modular structure)
│   ├── __init__.py
│   ├── config.py
│   ├── documentation.py
│   ├── quality.py
│   ├── standards.py
│   └── comments.py
├── utils/                      # Utility modules
│   ├── __init__.py
│   ├── config_loader.py
│   ├── llm_manager.py
│   ├── quality_analyzer.py
│   └── oci_llm.py
├── documentation/              # Project documentation
│   ├── BUSINESS_CASE.md
│   └── IMPROVEMENT_IDEAS.md
├── docs/                       # Generated documentation files
│   └── {session_id}/           # Session-based folders (YYYYMMDD_HHMMSS)
│       ├── readme.md
│       ├── codeflow.md
│       ├── architecture.md
│       ├── api_documentation.md
│       └── setup_guide.md
├── uploads/                    # Uploaded codebase folders
├── prompts/                    # Prompt standards
│   └── cline_standards.json
├── recommendations/            # Review comments and recommendations
├── pyproject.toml              # Project configuration (UV)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Common Commands

- **Install dependencies**: `uv sync`
- **Add a package**: `uv add <package-name>`
- **Remove a package**: `uv remove <package-name>`
- **Run app**: `uv run streamlit run app.py`
- **Run Python script**: `uv run python script.py`
- **List packages**: `uv pip list`

## Troubleshooting

### ModuleNotFoundError: No module named 'yaml'
```bash
uv add pyyaml
```

### ModuleNotFoundError: No module named 'litellm'
```bash
uv add litellm
```

### LLM not working
1. Check your API keys are set in environment variables
2. Verify the model name in `config.yaml` is correct
3. For OCI GenAI, ensure OCI config file exists at `~/.oci/config`
4. Check that the LLM provider is properly configured

### OCI GenAI not available
- Ensure `oci` and `langchain-oci` are installed: `uv add oci langchain-oci`
- Check OCI environment variables are set
- Verify OCI config file exists at `~/.oci/config`
- Ensure `enabled: true` in `config.yaml` under `llm.oci`

### Python version issues
- Ensure Python 3.9 or higher is installed (required for `langchain-oci`)
- Check with: `python --version`
- Update `pyproject.toml` if needed: `requires-python = ">=3.9,<4.0"`

## Development

### Adding New Documentation Types

1. Add the new type to `DEFAULT_DOC_TYPES` in `backend/config.py` or `config.yaml`
2. Add a template in the documentation generation function
3. Add a prompt field in the Standards UI
4. Update the unified view to handle the new type

### Customizing UI

The UI can be customized by modifying:
- CSS styles in the `st.markdown()` section at the top of `app.py`
- Color schemes in the gradient definitions
- Layout in the stage rendering functions

### Development Setup

1. Clone the repository
2. Install dependencies: `uv sync`
3. Copy `config.yaml` and customize as needed
4. Set environment variables
5. Run: `uv run streamlit run app.py`

## Notes

- All generated documentation is stored in `docs/` with session-based organization
- Uploaded codebases are stored in `uploads/` directory
- Prompt standards are versioned and tracked with timestamps
- Quality scores are calculated automatically based on document analysis
- Review comments support priority levels (Important/Mandatory)

## License

[Add your license here]
