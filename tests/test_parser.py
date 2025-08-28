import unittest
import os
import sys

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from resume_parser import ResumeParser
from entity_extractors import EntityExtractor
from text_extractors import TextExtractor


class TestResumeParser(unittest.TestCase):
    """Test cases for Resume Parser"""
    
    def setUp(self):
        self.parser = ResumeParser()
        self.entity_extractor = EntityExtractor()
        self.text_extractor = TextExtractor()
        
        # Sample resume text for testing
        self.sample_text = """
        John Doe
        Software Engineer
        Email: john.doe@email.com
        Phone: +1-555-123-4567
        LinkedIn: https://linkedin.com/in/johndoe
        
        EDUCATION
        Bachelor of Science in Computer Science
        Massachusetts Institute of Technology (MIT)
        Graduated: 2020
        
        EXPERIENCE
        Senior Software Engineer
        Tech Corporation
        June 2022 - Present
        Developed web applications using Python and JavaScript
        
        SKILLS
        Python, JavaScript, React, Django, PostgreSQL, Docker
        
        LANGUAGES
        English, Spanish
        """
    
    def test_extract_name(self):
        """Test name extraction"""
        name = self.entity_extractor.extract_name(self.sample_text)
        self.assertEqual(name, "John Doe")
    
    def test_extract_email(self):
        """Test email extraction"""
        email = self.entity_extractor.extract_email(self.sample_text)
        self.assertEqual(email, "john.doe@email.com")
    
    def test_extract_phone(self):
        """Test phone number extraction"""
        phone = self.entity_extractor.extract_phone(self.sample_text)
        self.assertIn("555-123-4567", phone)
    
    def test_extract_linkedin(self):
        """Test LinkedIn profile extraction"""
        linkedin = self.entity_extractor.extract_linkedin(self.sample_text)
        self.assertEqual(linkedin, "https://linkedin.com/in/johndoe")
    
    def test_extract_skills(self):
        """Test skills extraction"""
        skills = self.entity_extractor.extract_skills(self.sample_text)
        expected_skills = ["Python", "JavaScript", "React", "Django", "PostgreSQL", "Docker"]
        
        for skill in expected_skills:
            self.assertIn(skill, skills)
    
    def test_extract_languages(self):
        """Test language extraction"""
        languages = self.entity_extractor.extract_languages(self.sample_text)
        self.assertIn("English", languages)
        self.assertIn("Spanish", languages)
    
    def test_extract_education(self):
        """Test education extraction"""
        education = self.entity_extractor.extract_education(self.sample_text)
        self.assertTrue(len(education) > 0)
        
        # Check if degree contains relevant keywords
        if education:
            first_education = education[0]
            self.assertIn("Bachelor", first_education.get("degree", ""))
    
    def test_extract_experience(self):
        """Test experience extraction"""
        experience = self.entity_extractor.extract_experience(self.sample_text)
        self.assertTrue(len(experience) > 0)
    
    def test_text_extraction_txt(self):
        """Test TXT file text extraction"""
        # Create a temporary test file
        test_file_path = "test_resume.txt"
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(self.sample_text)
        
        try:
            extracted_text = self.text_extractor.extract_from_txt(test_file_path)
            self.assertIn("John Doe", extracted_text)
            self.assertIn("john.doe@email.com", extracted_text)
        finally:
            # Clean up
            if os.path.exists(test_file_path):
                os.remove(test_file_path)
    
    def test_parse_resume_with_sample_file(self):
        """Test parsing the sample resume file"""
        sample_file_path = os.path.join("data", "sample_resumes", "sample_resume.txt")
        
        if os.path.exists(sample_file_path):
            result = self.parser.parse_resume(sample_file_path)
            
            # Check that basic information is extracted
            self.assertIsInstance(result, dict)
            self.assertNotIn("error", result)
            self.assertTrue(result.get("name"))
            self.assertTrue(result.get("email"))
    
    def test_get_summary_stats(self):
        """Test summary statistics generation"""
        # Create mock parsed data
        mock_data = {
            "name": "John Doe",
            "email": "john.doe@email.com",
            "phone": "+1-555-123-4567",
            "education": [{"degree": "BS Computer Science"}],
            "experience": [{"position": "Software Engineer"}],
            "skills": ["Python", "JavaScript"],
            "languages": ["English"]
        }
        
        stats = self.parser.get_summary_stats(mock_data)
        
        self.assertTrue(stats["has_name"])
        self.assertTrue(stats["has_email"])
        self.assertTrue(stats["has_phone"])
        self.assertEqual(stats["education_count"], 1)
        self.assertEqual(stats["experience_count"], 1)
        self.assertEqual(stats["skills_count"], 2)
        self.assertGreater(stats["completeness_score"], 50)


if __name__ == '__main__':
    unittest.main()
