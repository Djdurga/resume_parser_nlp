"""
Resume Parser Usage Examples

This file demonstrates various ways to use the Resume Parser
"""

from resume_parser import ResumeParser
import json
import os


def example_1_parse_single_resume():
    """Example 1: Parse a single resume file"""
    print("=== Example 1: Parse Single Resume ===")
    
    parser = ResumeParser()
    
    # Parse the sample resume
    sample_path = os.path.join("data", "sample_resumes", "sample_resume.txt")
    
    if os.path.exists(sample_path):
        result = parser.parse_resume(sample_path)
        
        print(f"Name: {result.get('name', 'Not found')}")
        print(f"Email: {result.get('email', 'Not found')}")
        print(f"Phone: {result.get('phone', 'Not found')}")
        print(f"LinkedIn: {result.get('linkedin', 'Not found')}")
        print(f"Skills found: {len(result.get('skills', []))}")
        print(f"Education entries: {len(result.get('education', []))}")
        print(f"Experience entries: {len(result.get('experience', []))}")
        
        # Get completeness score
        stats = parser.get_summary_stats(result)
        print(f"Completeness Score: {stats['completeness_score']}/100")
    else:
        print("Sample resume not found!")


def example_2_extract_specific_info():
    """Example 2: Extract specific information types"""
    print("\n=== Example 2: Extract Specific Information ===")
    
    from entity_extractors import EntityExtractor
    from text_extractors import TextExtractor
    
    extractor = EntityExtractor()
    text_extractor = TextExtractor()
    
    # Sample text for demonstration
    sample_text = """
    John Smith
    Senior Developer
    Email: john.smith@company.com
    Phone: (555) 123-4567
    
    Skills: Python, JavaScript, React, Django, PostgreSQL, AWS
    """
    
    print("Sample Text Analysis:")
    print(f"Name: {extractor.extract_name(sample_text)}")
    print(f"Email: {extractor.extract_email(sample_text)}")
    print(f"Phone: {extractor.extract_phone(sample_text)}")
    print(f"Skills: {extractor.extract_skills(sample_text)}")


def example_3_batch_processing():
    """Example 3: Process multiple resumes"""
    print("\n=== Example 3: Batch Processing ===")
    
    parser = ResumeParser()
    
    # Check if we have a folder with resumes
    folder_path = os.path.join("data", "sample_resumes")
    
    if os.path.exists(folder_path):
        results = parser.parse_multiple_resumes(folder_path)
        
        print(f"Found {len(results)} resume(s) to process:")
        
        for filename, result in results.items():
            print(f"\n📄 {filename}:")
            if "error" in result:
                print(f"  ❌ Error: {result['error']}")
            else:
                print(f"  ✅ Name: {result.get('name', 'Not found')}")
                print(f"  📧 Email: {result.get('email', 'Not found')}")
                stats = parser.get_summary_stats(result)
                print(f"  📊 Score: {stats['completeness_score']}/100")
    else:
        print("Sample folder not found!")


def example_4_save_results():
    """Example 4: Save parsing results to files"""
    print("\n=== Example 4: Save Results ===")
    
    parser = ResumeParser()
    sample_path = os.path.join("data", "sample_resumes", "sample_resume.txt")
    
    if os.path.exists(sample_path):
        result = parser.parse_resume(sample_path)
        
        # Save as JSON
        output_file = "parsed_resume_example.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Results saved to {output_file}")
        
        # Create a summary report
        stats = parser.get_summary_stats(result)
        
        report = f"""
Resume Parsing Report
=====================
File: {result.get('file_path', 'Unknown')}
Name: {result.get('name', 'Not found')}
Email: {result.get('email', 'Not found')}
Phone: {result.get('phone', 'Not found')}
LinkedIn: {result.get('linkedin', 'Not found')}

Education: {len(result.get('education', []))} entries
Experience: {len(result.get('experience', []))} entries
Skills: {len(result.get('skills', []))} found
Languages: {len(result.get('languages', []))} found

Completeness Score: {stats['completeness_score']}/100

Top Skills:
{chr(10).join(['- ' + skill for skill in result.get('skills', [])[:10]])}
"""
        
        report_file = "resume_report.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"📊 Report saved to {report_file}")
    else:
        print("Sample resume not found!")


def main():
    """Run all examples"""
    print("🔍 Resume Parser - Usage Examples")
    print("=" * 50)
    
    try:
        example_1_parse_single_resume()
        example_2_extract_specific_info()
        example_3_batch_processing()
        example_4_save_results()
        
        print("\n" + "=" * 50)
        print("✅ All examples completed successfully!")
        print("\nTo use the Resume Parser in your own code:")
        print("1. from resume_parser import ResumeParser")
        print("2. parser = ResumeParser()")
        print("3. result = parser.parse_resume('path/to/resume.pdf')")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")


if __name__ == "__main__":
    main()
