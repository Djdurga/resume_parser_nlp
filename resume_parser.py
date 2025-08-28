import os
from typing import Dict, Any
from text_extractors import TextExtractor
from entity_extractors import EntityExtractor


class ResumeParser:
    """Main Resume Parser class"""
    
    def __init__(self):
        self.text_extractor = TextExtractor()
        self.entity_extractor = EntityExtractor()
    
    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a resume file and extract structured information
        
        Args:
            file_path (str): Path to the resume file
            
        Returns:
            Dict[str, Any]: Extracted information from the resume
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Extract text from file
        try:
            text = self.text_extractor.extract_text(file_path)
            if not text:
                return {"error": "Could not extract text from file"}
        except Exception as e:
            return {"error": f"Error extracting text: {str(e)}"}
        
        # Extract entities
        parsed_data = {
            "file_path": file_path,
            "raw_text_length": len(text),
            "name": self.entity_extractor.extract_name(text),
            "email": self.entity_extractor.extract_email(text),
            "phone": self.entity_extractor.extract_phone(text),
            "linkedin": self.entity_extractor.extract_linkedin(text),
            "education": self.entity_extractor.extract_education(text),
            "experience": self.entity_extractor.extract_experience(text),
            "skills": self.entity_extractor.extract_skills(text),
            "languages": self.entity_extractor.extract_languages(text)
        }
        
        return parsed_data
    
    def parse_multiple_resumes(self, folder_path: str) -> Dict[str, Dict[str, Any]]:
        """
        Parse multiple resume files in a folder
        
        Args:
            folder_path (str): Path to folder containing resume files
            
        Returns:
            Dict[str, Dict[str, Any]]: Dictionary with filename as key and parsed data as value
        """
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Folder not found: {folder_path}")
        
        results = {}
        supported_extensions = ['.pdf', '.docx', '.txt']
        
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            
            # Check if file has supported extension
            if any(filename.lower().endswith(ext) for ext in supported_extensions):
                try:
                    results[filename] = self.parse_resume(file_path)
                except Exception as e:
                    results[filename] = {"error": str(e)}
        
        return results
    
    def get_summary_stats(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get summary statistics from parsed resume data
        
        Args:
            parsed_data (Dict[str, Any]): Parsed resume data
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if "error" in parsed_data:
            return {"error": "Cannot generate stats for failed parse"}
        
        stats = {
            "has_name": bool(parsed_data.get("name")),
            "has_email": bool(parsed_data.get("email")),
            "has_phone": bool(parsed_data.get("phone")),
            "has_linkedin": bool(parsed_data.get("linkedin")),
            "education_count": len(parsed_data.get("education", [])),
            "experience_count": len(parsed_data.get("experience", [])),
            "skills_count": len(parsed_data.get("skills", [])),
            "languages_count": len(parsed_data.get("languages", [])),
            "completeness_score": 0
        }
        
        # Calculate completeness score (0-100)
        score = 0
        if stats["has_name"]: score += 20
        if stats["has_email"]: score += 20
        if stats["has_phone"]: score += 10
        if stats["education_count"] > 0: score += 20
        if stats["experience_count"] > 0: score += 20
        if stats["skills_count"] > 0: score += 10
        
        stats["completeness_score"] = score
        
        return stats


def main():
    """Example usage of the Resume Parser"""
    parser = ResumeParser()
    
    # Example: Parse a single resume
    try:
        # Get the current directory and build the path to sample resume
        current_dir = os.path.dirname(os.path.abspath(__file__))
        sample_resume_path = os.path.join(current_dir, "data", "sample_resumes", "sample_resume.txt")
        
        if os.path.exists(sample_resume_path):
            result = parser.parse_resume(sample_resume_path)
            print("Parsed Resume Data:")
            print("==================")
            
            for key, value in result.items():
                if key == "raw_text_length":
                    continue
                print(f"{key.title()}: {value}")
            
            print("\nSummary Stats:")
            print("==============")
            stats = parser.get_summary_stats(result)
            for key, value in stats.items():
                print(f"{key.title()}: {value}")
        else:
            print("Sample resume file not found. Please add a resume file to test the parser.")
            print("Supported formats: PDF, DOCX, TXT")
            print(f"Looking for file at: {sample_resume_path}")
            
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
