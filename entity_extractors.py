import re
import spacy
from typing import List, Dict, Any
import phonenumbers
from phonenumbers import NumberParseException


class EntityExtractor:
    """Extract various entities from resume text"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model 'en_core_web_sm' not found. Please install it using:")
            print("python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def extract_name(self, text: str) -> str:
        """Extract person's name from resume text"""
        if self.nlp:
            doc = self.nlp(text)
            # Look for PERSON entities in the first few lines
            lines = text.split('\n')[:5]
            for line in lines:
                line_doc = self.nlp(line)
                for ent in line_doc.ents:
                    if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
                        return ent.text.strip()
        
        # Fallback: look for name patterns in first few lines
        lines = text.split('\n')[:3]
        for line in lines:
            line = line.strip()
            # Look for lines with 2-3 words that could be a name
            if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+( [A-Z][a-z]+)?$', line):
                return line
        
        return ""
    
    def extract_email(self, text: str) -> str:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else ""
    
    def extract_phone(self, text: str) -> str:
        """Extract phone number from text"""
        # Try to parse with phonenumbers library
        phone_patterns = [
            r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'(\+?\d{1,3}[-.\s]?)?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
            r'(\+?\d{1,3}[-.\s]?)?\d{10}'
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                # Clean and validate the phone number
                phone = re.sub(r'[^\d+]', '', ''.join(matches[0]) if isinstance(matches[0], tuple) else matches[0])
                if len(phone) >= 10:
                    return matches[0] if isinstance(matches[0], str) else ''.join(matches[0])
        
        return ""
    
    def extract_linkedin(self, text: str) -> str:
        """Extract LinkedIn profile URL"""
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+'
        matches = re.findall(linkedin_pattern, text, re.IGNORECASE)
        return matches[0] if matches else ""
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education information"""
        education = []
        
        # Common degree patterns
        degree_patterns = [
            r'(Bachelor[\'s]?|BS|BA|B\.S\.|B\.A\.)[\s\w]*',
            r'(Master[\'s]?|MS|MA|M\.S\.|M\.A\.|MBA)[\s\w]*',
            r'(PhD|Ph\.D\.|Doctorate|Doctor)[\s\w]*',
            r'(Associate|AS|AA|A\.S\.|A\.A\.)[\s\w]*'
        ]
        
        # Years pattern
        year_pattern = r'(19|20)\d{2}'
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            for pattern in degree_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    degree_match = re.search(pattern, line, re.IGNORECASE)
                    if degree_match:
                        degree = degree_match.group().strip()
                        
                        # Look for institution in the same line or nearby lines
                        institution = ""
                        year = ""
                        
                        # Extract year
                        year_match = re.search(year_pattern, line)
                        if year_match:
                            year = year_match.group()
                        
                        # Look for institution (often on the same line or next line)
                        context_lines = lines[max(0, i-1):i+3]
                        for ctx_line in context_lines:
                            # Remove degree from line to find institution
                            clean_line = re.sub(pattern, '', ctx_line, flags=re.IGNORECASE).strip()
                            clean_line = re.sub(year_pattern, '', clean_line).strip()
                            clean_line = re.sub(r'[,\-\|\.]', '', clean_line).strip()
                            
                            if len(clean_line) > 3 and not re.match(r'^\d+$', clean_line):
                                institution = clean_line
                                break
                        
                        education.append({
                            'degree': degree,
                            'institution': institution,
                            'year': year
                        })
                        break
        
        return education
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience"""
        experience = []
        
        # Look for experience section
        exp_section_pattern = r'(?i)(experience|employment|work history|professional experience).*?(?=education|skills|projects|$)'
        exp_match = re.search(exp_section_pattern, text, re.DOTALL)
        
        if exp_match:
            exp_text = exp_match.group()
            
            # Look for job titles and companies
            job_patterns = [
                r'([A-Z][a-z\s]+(?:Engineer|Developer|Manager|Analyst|Consultant|Specialist|Director|Lead))',
                r'([A-Z][a-z\s]+(?:at|@)\s+([A-Z][a-zA-Z\s&.]+))'
            ]
            
            # Date patterns
            date_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}|\d{4})\s*[-–]\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}|\d{4}|Present)'
            
            lines = exp_text.split('\n')
            current_job = {}
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Check for job title
                for pattern in job_patterns:
                    if re.search(pattern, line):
                        if current_job:
                            experience.append(current_job)
                        current_job = {'position': line, 'company': '', 'duration': '', 'description': ''}
                        break
                
                # Check for dates
                date_match = re.search(date_pattern, line)
                if date_match and current_job:
                    current_job['duration'] = date_match.group()
                
                # Add to description if we have a current job
                if current_job and 'position' in current_job and line != current_job['position']:
                    if not current_job['description']:
                        current_job['description'] = line
                    else:
                        current_job['description'] += ' ' + line
            
            if current_job:
                experience.append(current_job)
        
        return experience
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text"""
        # Load common skills list
        common_skills = self._get_common_skills()
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in common_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        # Look for skills section specifically
        skills_section_pattern = r'(?i)(skills|technical skills|core competencies).*?(?=experience|education|projects|$)'
        skills_match = re.search(skills_section_pattern, text, re.DOTALL)
        
        if skills_match:
            skills_text = skills_match.group()
            # Extract comma-separated or bullet-pointed skills
            skill_items = re.findall(r'([A-Za-z][A-Za-z0-9+#.\s]+)', skills_text)
            for item in skill_items:
                item = item.strip()
                if len(item) > 2 and item not in found_skills:
                    found_skills.append(item)
        
        return list(set(found_skills))  # Remove duplicates
    
    def extract_languages(self, text: str) -> List[str]:
        """Extract languages from resume text"""
        languages = []
        
        # Common languages
        common_languages = [
            'English', 'Spanish', 'French', 'German', 'Italian', 'Portuguese',
            'Chinese', 'Japanese', 'Korean', 'Arabic', 'Hindi', 'Russian',
            'Dutch', 'Swedish', 'Norwegian', 'Danish', 'Finnish'
        ]
        
        text_lower = text.lower()
        for lang in common_languages:
            if lang.lower() in text_lower:
                languages.append(lang)
        
        return languages
    
    def _get_common_skills(self) -> List[str]:
        """Get list of common technical skills"""
        return [
            # Programming Languages
            'Python', 'Java', 'JavaScript', 'C++', 'C#', 'C', 'R', 'PHP', 'Ruby',
            'Go', 'Rust', 'Kotlin', 'Swift', 'TypeScript', 'Scala', 'Perl',
            
            # Web Technologies
            'HTML', 'CSS', 'React', 'Angular', 'Vue.js', 'Node.js', 'Express.js',
            'Django', 'Flask', 'Spring', 'Bootstrap', 'jQuery',
            
            # Databases
            'SQL', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite', 'Oracle',
            'Cassandra', 'DynamoDB',
            
            # Cloud & DevOps
            'AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes', 'Jenkins',
            'Git', 'GitHub', 'GitLab', 'CI/CD', 'Terraform', 'Ansible',
            
            # Data Science & ML
            'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn',
            'Pandas', 'NumPy', 'Matplotlib', 'Seaborn', 'Jupyter', 'Data Analysis',
            'Statistics', 'Neural Networks', 'NLP', 'Computer Vision',
            
            # Tools & Frameworks
            'Linux', 'Unix', 'Windows', 'macOS', 'Agile', 'Scrum', 'Jira',
            'Confluence', 'Slack', 'Microsoft Office', 'Excel', 'PowerBI', 'Tableau'
        ]
