# Manager Review Dashboard

A beautiful Streamlit-based dashboard for managers to review codebase versions, track component scores, and provide recommendations.

## Features

- 📊 **Version Dashboard**: View scores for each codebase version
- 📈 **Component Analysis**: Detailed scores for:
  - Code Quality
  - Logging
  - Documentation
  - Test Cases Coverage
  - QA Remarks
  - Security Vulnerability
- 📋 **Version History**: Track component scores across previous versions
- 💬 **Manager Comments**: Add comments and recommendations for each component
- 🔴 **Mandatory Recommendations**: Mark recommendations as mandatory and save them to structured .md files
- 🎨 **Modern UI**: Attractive, responsive design with gradient cards and intuitive navigation

## Installation

### Prerequisites
- Python 3.8 or higher
- [UV](https://github.com/astral-sh/uv) package manager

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

1. **View Versions**: The dashboard displays all codebase versions with overall scores
2. **Expand Details**: Click on "View Details" to see component-specific scores
3. **View History**: Click "View History" to see scores from previous versions
4. **Add Comments**: Use the comment section to provide feedback
5. **Mark Recommendations**: Check the appropriate boxes for required actions
6. **Save Mandatory Recommendations**: Mark recommendations as mandatory and save them

## File Structure

```
manager_review/
├── app.py                 # Main Streamlit application
├── backend.py             # Backend functions (placeholder)
├── pyproject.toml         # Project configuration (UV)
├── requirements.txt       # Python dependencies (for compatibility)
├── README.md             # This file
└── recommendations/      # Directory for saved recommendations (auto-created)
    └── MANDATORY_RECOMMENDATIONS.md
```

## Backend Implementation

The `backend.py` module contains placeholder functions. Replace these with your actual data sources:

- `get_review_versions()`: Fetch version data from your source
- `get_component_scores(version_id)`: Fetch component scores for a version
- `save_mandatory_recommendations(recommendation_data)`: Save recommendations (currently saves to .md files)

## Customization

The UI can be customized by modifying:
- CSS styles in the `st.markdown()` section at the top of `app.py`
- Color schemes in the gradient definitions
- Component layout in the `render_component_scores()` function

## Notes

- All recommendations are saved in the `recommendations/` directory
- Mandatory recommendations are appended to `MANDATORY_RECOMMENDATIONS.md`
- Individual recommendation files are named: `{version_id}_{component}_{timestamp}.md`

## Review Documentation Structure

The dashboard analyzes review documentation files to generate transparent score breakdowns. Place your review documentation files in the `docs/` folder:

### Expected File Structure:
```
docs/
├── {version_id}/
│   ├── code_quality.md
│   ├── logging.md
│   ├── documentation.md
│   ├── test_coverage.md
│   ├── qa_remarks.md
│   └── security.md
```

### Alternative Structure:
```
docs/
├── {version_id}_code_quality.md
├── {version_id}_logging.md
├── {version_id}_documentation.md
├── {version_id}_test_coverage.md
├── {version_id}_qa_remarks.md
└── {version_id}_security.md
```

### OpenAI Integration

1. Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

2. The LLM will analyze review documentation and provide:
   - Overall component score (0-100)
   - Sub-component scores with justifications
   - Manager-level review comments

3. If OpenAI is not configured or documentation is missing, placeholder data will be shown.

### Score Transparency

Click on any component card to see:
- Overall score breakdown
- Sub-component scores (5 sub-components per main component)
- Justification for each sub-component score
- Manager review comments

This provides full transparency into how each score was calculated.

