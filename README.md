# Documentation Review Dashboard

A Streamlit-based dashboard for generating, reviewing, and managing codebase documentation using cline (with placeholder integration).

## Features

### 📁 Stage 1: Documentation Generation
- **Codebase Upload**: Upload your codebase folder or provide a path
- **Cline Integration**: Trigger cline to generate documentation (placeholder mode)
- **Smart Detection**: Automatically detects existing documentation and suggests git diff mode
- **Multiple Doc Types**: Generate readme, codeflow, architecture, API docs, and setup guides
- **File Management**: View and download generated documentation files

### 📊 Stage 2: Unified Documentation View
- **File Selection**: Select documentation files from previous generations
- **View Modes**: Choose between concise or detailed unified view
- **Unified Overview**: Combine multiple documentation files into a single view
- **Export**: Download unified documentation as markdown

### ⚙️ Review Stage: Cline Prompt Standards
- **Custom Prompts**: Edit prompts for different documentation types
- **Rules Management**: Define rules that cline should follow
- **Settings Control**: Configure detail level, language, and other settings
- **Version Control**: Track changes to prompt standards

## Installation

### Prerequisites
- Python 3.8 or higher
- [UV](https://github.com/astral-sh/uv) package manager (optional)

### Setup

1. Install UV (if not already installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Install dependencies using UV:
```bash
uv pip install -r requirements.txt
```

Or using pyproject.toml:
```bash
uv pip install -e .
```

3. Run the application:
```bash
streamlit run app.py
```

Or with UV:
```bash
uv run streamlit run app.py
```

## Usage

### Stage 1: Generate Documentation

1. **Upload Codebase**: 
   - Upload a zip file containing your codebase, OR
   - Provide a local path to your codebase folder

2. **Select Documentation Types**:
   - Choose which types of documentation to generate (readme, codeflow, architecture, etc.)

3. **Generate**:
   - Click "Generate Documentation" to trigger cline (currently in placeholder mode)
   - System will create dummy documentation files as placeholders

4. **Review Generated Files**:
   - View generated documentation files
   - Download individual files or preview content

### Stage 2: Unified View

1. **Select Session**: Choose a documentation generation session from the dropdown

2. **Select Files**: Check the documentation files you want to include in the unified view

3. **Choose View Mode**:
   - **Concise**: Shows summaries and key information
   - **Detailed**: Shows full content of all selected files

4. **Generate Unified View**: Click to create and view the unified documentation

5. **Download**: Export the unified view as a markdown file

### Review Stage: Manage Standards

1. **View Current Standards**: Review existing cline prompt standards and rules

2. **Edit Rules**: Modify general rules that cline should follow

3. **Customize Prompts**: Edit prompts for each documentation type (readme, codeflow, etc.)

4. **Update Settings**: Configure detail level, language, and other generation settings

5. **Save**: Save changes to be used in future documentation generation

## Workflow

### Flow 1: No Documentation Exists
1. User uploads codebase folder
2. System detects no existing documentation
3. Cline generates documentation based on complete codebase
4. Generated files are displayed and can be reviewed

### Flow 2: Documentation Exists but Not for Recent Changes
1. User uploads codebase folder
2. System detects existing documentation
3. User enables "Generate docs only for recent changes (git diff)"
4. Cline generates documentation based on git diff of recent changes
5. New documentation files are created for the changes

## File Structure

```
manager_review/
├── app.py                 # Main Streamlit application
├── backend.py             # Backend functions (cline integration placeholder)
├── pyproject.toml         # Project configuration (UV)
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── docs/                  # Generated documentation files
│   └── {session_id}/      # Session-based folders (YYYYMMDD_HHMMSS)
│       ├── readme.md
│       ├── codeflow.md
│       ├── architecture.md
│       ├── api_documentation.md
│       └── setup_guide.md
├── uploads/               # Uploaded codebase folders
├── prompts/               # Cline prompt standards
│   └── cline_standards.json
└── recommendations/       # Review comments and recommendations
```

## Cline Integration (Placeholder)

Currently, the application uses placeholder/dummy documentation files. The cline integration is set up as a placeholder that will be connected later.

### Expected Cline Integration

The `trigger_cline_documentation_generation()` function in `backend.py` is designed to:
- Accept codebase path and documentation types
- Call cline via bash command (placeholder)
- Return generated documentation file paths

### Placeholder Mode

In placeholder mode, the system:
- Creates dummy documentation files with sample content
- Mimics the expected structure and format
- Allows full UI testing without cline integration

### Future Integration

When connecting cline:
1. Replace the placeholder in `trigger_cline_documentation_generation()`
2. Update the bash command to call actual cline
3. Ensure cline output matches expected file structure
4. Test with real codebase

## Configuration

### Cline Prompt Standards

Prompt standards are stored in `prompts/cline_standards.json` and can be edited through the UI in the Review Stage tab.

### Documentation Types

Default documentation types:
- `readme`: README.md file
- `codeflow`: Code flow documentation
- `architecture`: Architecture documentation
- `api_documentation`: API documentation
- `setup_guide`: Setup and installation guide

## Notes

- All generated documentation is stored in `docs/` with session-based organization
- Cline integration is currently a placeholder - replace with actual cline calls when ready
- Uploaded codebases are stored in `uploads/` directory
- Prompt standards are versioned and tracked with timestamps

## Development

### Adding New Documentation Types

1. Add the new type to `DEFAULT_DOC_TYPES` in `backend.py`
2. Add a template in `get_dummy_documentation_content()` function
3. Add a prompt field in the Review Stage UI
4. Update the unified view to handle the new type

### Customizing UI

The UI can be customized by modifying:
- CSS styles in the `st.markdown()` section at the top of `app.py`
- Color schemes in the gradient definitions
- Layout in the stage rendering functions

## License

[Add your license here]
