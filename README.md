# Resume Parser

A comprehensive Python-based resume parser that extracts structured information from resumes in various formats (PDF, DOCX, TXT).

## Features

- **Multi-format Support**: Parse PDF, DOCX, and TXT files
- **Information Extraction**: Extract name, contact details, education, experience, skills, and more
- **Named Entity Recognition**: Uses spaCy for intelligent entity extraction
- **Contact Information**: Extract emails, phone numbers, and LinkedIn profiles
- **Skills Detection**: Identify technical and soft skills
- **Education Parsing**: Extract degrees, institutions, and graduation years
- **Experience Extraction**: Parse work experience with dates and descriptions

## Installation

1. Install the required packages:
```bash
pip install -r requirements.txt
```

2. Download spaCy language model:
```bash
python -m spacy download en_core_web_sm
```

## Usage

### Basic Usage

```python
from resume_parser import ResumeParser

# Initialize the parser
parser = ResumeParser()

# Parse a resume
result = parser.parse_resume('path/to/resume.pdf')
print(result)
```

### Example Output

```json
{
    "name": "John Doe",
    "email": "john.doe@email.com",
    "phone": "+1-555-123-4567",
    "linkedin": "https://linkedin.com/in/johndoe",
    "education": [
        {
            "degree": "Bachelor of Science in Computer Science",
            "institution": "MIT",
            "year": "2020"
        }
    ],
    "experience": [
        {
            "position": "Software Engineer",
            "company": "Tech Corp",
            "duration": "2020-2023",
            "description": "Developed web applications..."
        }
    ],
    "skills": ["Python", "JavaScript", "Machine Learning", "SQL"],
    "languages": ["English", "Spanish"]
}
```

## Project Structure

```
nlp/
├── resume_parser.py          # Main parser class
├── text_extractors.py       # File format extractors
├── entity_extractors.py     # Information extraction utilities
├── data/                     # Sample data and patterns
│   ├── skills_list.txt      # Common skills database
│   └── sample_resumes/      # Sample resume files
├── tests/                    # Unit tests
│   └── test_parser.py
├── requirements.txt          # Dependencies
└── README.md                # This file
```

## Contributing

Feel free to contribute by adding new features, improving extraction accuracy, or supporting additional file formats.
