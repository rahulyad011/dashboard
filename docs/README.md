# Review Documentation

This folder contains review documentation files that are analyzed by the LLM to generate transparent score breakdowns.

## Folder Structure

Place your review documentation files in one of these formats:

### Option 1: Version-based folders
```
docs/
└── v1.2.3/
    ├── code_quality.md
    ├── logging.md
    ├── documentation.md
    ├── test_coverage.md
    ├── qa_remarks.md
    └── security.md
```

### Option 2: Flat structure
```
docs/
├── v1.2.3_code_quality.md
├── v1.2.3_logging.md
├── v1.2.3_documentation.md
├── v1.2.3_test_coverage.md
├── v1.2.3_qa_remarks.md
└── v1.2.3_security.md
```

## File Naming

- Version ID should match the version ID in your review system (e.g., `v1.2.3`)
- Component keys:
  - `code_quality.md`
  - `logging.md`
  - `documentation.md`
  - `test_coverage.md`
  - `qa_remarks.md`
  - `security.md`

## Documentation Content

Each `.md` file should contain review information about that specific component. The LLM will analyze this content and generate:

1. **Overall Score** (0-100) for the component
2. **Sub-component Scores** with justifications:
   - Code Quality: Structure, Readability, Complexity, Best Practices, Error Handling
   - Logging: Coverage, Levels, Message Quality, Structure, Security
   - Documentation: API Docs, Comments, README, Architecture, Examples
   - Test Coverage: Unit Tests, Integration Tests, Quality, Edge Cases, Documentation
   - QA Remarks: Functional, Performance, Compatibility, UAT, Bug Resolution
   - Security: Vulnerabilities, Auth, Data Protection, Dependencies, Best Practices
3. **Manager Review Comments** - High-level summary

## Example Content

Your review documentation can include:
- Code review findings
- Test results
- Security scan results
- Documentation completeness
- QA feedback
- Any relevant metrics or observations

The LLM will intelligently extract and analyze this information to provide transparent scoring.

