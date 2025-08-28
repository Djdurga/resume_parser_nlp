"""
Interactive Resume Parser Demo

This script provides an interactive way to test the Resume Parser
with your own resume files or the provided sample.
"""

import os
import json
from resume_parser import ResumeParser


def print_separator(title=""):
    """Print a formatted separator"""
    if title:
        print(f"\n{'='*20} {title} {'='*20}")
    else:
        print("="*60)


def format_parsed_data(data):
    """Format parsed data for better display"""
    if "error" in data:
        return f"Error: {data['error']}"
    
    formatted = []
    
    # Basic Information
    formatted.append("📋 BASIC INFORMATION")
    formatted.append(f"Name: {data.get('name', 'Not found')}")
    formatted.append(f"Email: {data.get('email', 'Not found')}")
    formatted.append(f"Phone: {data.get('phone', 'Not found')}")
    formatted.append(f"LinkedIn: {data.get('linkedin', 'Not found')}")
    
    # Education
    formatted.append("\n🎓 EDUCATION")
    education = data.get('education', [])
    if education:
        for i, edu in enumerate(education, 1):
            formatted.append(f"{i}. {edu.get('degree', 'Unknown degree')}")
            if edu.get('institution'):
                formatted.append(f"   Institution: {edu['institution']}")
            if edu.get('year'):
                formatted.append(f"   Year: {edu['year']}")
    else:
        formatted.append("No education information found")
    
    # Experience
    formatted.append("\n💼 WORK EXPERIENCE")
    experience = data.get('experience', [])
    if experience:
        for i, exp in enumerate(experience, 1):
            formatted.append(f"{i}. {exp.get('position', 'Unknown position')}")
            if exp.get('company'):
                formatted.append(f"   Company: {exp['company']}")
            if exp.get('duration'):
                formatted.append(f"   Duration: {exp['duration']}")
            if exp.get('description'):
                formatted.append(f"   Description: {exp['description'][:100]}...")
    else:
        formatted.append("No work experience found")
    
    # Skills
    formatted.append("\n🔧 SKILLS")
    skills = data.get('skills', [])
    if skills:
        # Group skills by type (basic categorization)
        tech_skills = [s for s in skills if any(tech in s.lower() for tech in ['python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 'angular', 'vue', 'node', 'django', 'flask', 'spring'])]
        other_skills = [s for s in skills if s not in tech_skills]
        
        if tech_skills:
            formatted.append(f"Technical: {', '.join(tech_skills[:10])}")  # Limit to first 10
        if other_skills:
            formatted.append(f"Other: {', '.join(other_skills[:10])}")  # Limit to first 10
        
        formatted.append(f"Total skills found: {len(skills)}")
    else:
        formatted.append("No skills found")
    
    # Languages
    formatted.append("\n🌍 LANGUAGES")
    languages = data.get('languages', [])
    if languages:
        formatted.append(f"Languages: {', '.join(languages)}")
    else:
        formatted.append("No languages found")
    
    return "\n".join(formatted)


def main():
    """Main interactive demo function"""
    print_separator("Resume Parser Demo")
    print("Welcome to the Resume Parser!")
    print("This tool can extract structured information from PDF, DOCX, and TXT resume files.")
    
    parser = ResumeParser()
    
    while True:
        print_separator()
        print("Options:")
        print("1. Parse a single resume file")
        print("2. Parse the sample resume")
        print("3. Parse all resumes in a folder")
        print("4. Run tests")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            # Parse single file
            file_path = input("Enter the path to your resume file: ").strip().strip('"')
            
            if not os.path.exists(file_path):
                print(f"❌ File not found: {file_path}")
                continue
            
            try:
                print_separator("Parsing Resume")
                result = parser.parse_resume(file_path)
                
                print(format_parsed_data(result))
                
                # Show summary stats
                print_separator("Summary Statistics")
                stats = parser.get_summary_stats(result)
                for key, value in stats.items():
                    if key != "completeness_score":
                        print(f"{key.replace('_', ' ').title()}: {value}")
                print(f"\n📊 Completeness Score: {stats['completeness_score']}/100")
                
                # Ask if user wants to save results
                save = input("\nSave results to JSON file? (y/n): ").strip().lower()
                if save == 'y':
                    output_file = f"parsed_resume_{os.path.splitext(os.path.basename(file_path))[0]}.json"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(result, f, indent=2, ensure_ascii=False)
                    print(f"✅ Results saved to {output_file}")
                
            except Exception as e:
                print(f"❌ Error parsing resume: {e}")
        
        elif choice == '2':
            # Parse sample resume
            sample_path = os.path.join("data", "sample_resumes", "sample_resume.txt")
            
            if not os.path.exists(sample_path):
                print("❌ Sample resume not found. Please make sure the data folder exists.")
                continue
            
            try:
                print_separator("Parsing Sample Resume")
                result = parser.parse_resume(sample_path)
                print(format_parsed_data(result))
                
                # Show summary stats
                print_separator("Summary Statistics")
                stats = parser.get_summary_stats(result)
                for key, value in stats.items():
                    if key != "completeness_score":
                        print(f"{key.replace('_', ' ').title()}: {value}")
                print(f"\n📊 Completeness Score: {stats['completeness_score']}/100")
                
            except Exception as e:
                print(f"❌ Error parsing sample resume: {e}")
        
        elif choice == '3':
            # Parse folder
            folder_path = input("Enter the path to the folder containing resume files: ").strip().strip('"')
            
            if not os.path.exists(folder_path):
                print(f"❌ Folder not found: {folder_path}")
                continue
            
            try:
                print_separator("Parsing Multiple Resumes")
                results = parser.parse_multiple_resumes(folder_path)
                
                if not results:
                    print("No supported resume files found in the folder.")
                    print("Supported formats: PDF, DOCX, TXT")
                    continue
                
                for filename, result in results.items():
                    print_separator(f"Resume: {filename}")
                    if "error" in result:
                        print(f"❌ Error: {result['error']}")
                    else:
                        stats = parser.get_summary_stats(result)
                        print(f"✅ Successfully parsed")
                        print(f"Name: {result.get('name', 'Not found')}")
                        print(f"Email: {result.get('email', 'Not found')}")
                        print(f"Completeness Score: {stats['completeness_score']}/100")
                
                # Ask if user wants to save all results
                save = input("\nSave all results to JSON file? (y/n): ").strip().lower()
                if save == 'y':
                    output_file = "batch_parsed_resumes.json"
                    with open(output_file, 'w', encoding='utf-8') as f:
                        json.dump(results, f, indent=2, ensure_ascii=False)
                    print(f"✅ Results saved to {output_file}")
                
            except Exception as e:
                print(f"❌ Error parsing resumes: {e}")
        
        elif choice == '4':
            # Run tests
            print_separator("Running Tests")
            try:
                import subprocess
                result = subprocess.run([
                    "C:/Users/DURRANI/AppData/Local/Programs/Python/Python313/python.exe", 
                    "-m", "pytest", "tests/", "-v"
                ], capture_output=True, text=True, cwd=os.getcwd())
                
                if result.returncode == 0:
                    print("✅ All tests passed!")
                    print(result.stdout)
                else:
                    print("❌ Some tests failed:")
                    print(result.stdout)
                    print(result.stderr)
            except Exception as e:
                print(f"❌ Error running tests: {e}")
                print("You can manually run tests with: python -m pytest tests/ -v")
        
        elif choice == '5':
            print("👋 Thank you for using Resume Parser!")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    main()
