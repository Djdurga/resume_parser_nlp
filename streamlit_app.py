import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import json
import tempfile
import os
from datetime import datetime
import io
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# Import our resume parser modules
from resume_parser import ResumeParser
from entity_extractors import EntityExtractor


class ResumeAnalyzer:
    """Advanced Resume Analysis with improvement suggestions"""
    
    def __init__(self):
        self.parser = ResumeParser()
        self.entity_extractor = EntityExtractor()
    
    def analyze_resume_quality(self, parsed_data):
        """Analyze resume quality and provide detailed scoring"""
        if "error" in parsed_data:
            return {"error": "Cannot analyze failed parse"}
        
        analysis = {
            "basic_info_score": 0,
            "contact_score": 0,
            "education_score": 0,
            "experience_score": 0,
            "skills_score": 0,
            "overall_score": 0,
            "recommendations": [],
            "strengths": [],
            "weaknesses": []
        }
        
        # Basic Information Scoring (25 points)
        if parsed_data.get('name'):
            analysis["basic_info_score"] += 25
            analysis["strengths"].append("✅ Name clearly identified")
        else:
            analysis["weaknesses"].append("❌ Name not found or unclear")
            analysis["recommendations"].append("📝 Make sure your name is prominently displayed at the top")
        
        # Contact Information Scoring (20 points)
        contact_score = 0
        if parsed_data.get('email'):
            contact_score += 10
            analysis["strengths"].append("✅ Email address found")
        else:
            analysis["weaknesses"].append("❌ Email address missing")
            analysis["recommendations"].append("📧 Add a professional email address")
        
        if parsed_data.get('phone'):
            contact_score += 5
            analysis["strengths"].append("✅ Phone number found")
        else:
            analysis["recommendations"].append("📱 Consider adding a phone number")
        
        if parsed_data.get('linkedin'):
            contact_score += 5
            analysis["strengths"].append("✅ LinkedIn profile included")
        else:
            analysis["recommendations"].append("🔗 Add your LinkedIn profile URL")
        
        analysis["contact_score"] = contact_score
        
        # Education Scoring (20 points)
        education = parsed_data.get('education', [])
        if education and len(education) > 0:
            # Filter out obvious parsing errors
            valid_education = [edu for edu in education if len(edu.get('degree', '')) > 10]
            if valid_education:
                analysis["education_score"] = min(20, len(valid_education) * 10)
                analysis["strengths"].append(f"✅ {len(valid_education)} education entry(ies) found")
            else:
                analysis["recommendations"].append("🎓 Clearly format your education section with degree, institution, and graduation year")
        else:
            analysis["recommendations"].append("🎓 Add education information")
        
        # Experience Scoring (20 points)
        experience = parsed_data.get('experience', [])
        if experience and len(experience) > 0:
            analysis["experience_score"] = min(20, len(experience) * 7)
            analysis["strengths"].append(f"✅ {len(experience)} work experience entry(ies) found")
            
            # Check for date ranges
            dated_experience = [exp for exp in experience if exp.get('duration')]
            if dated_experience:
                analysis["strengths"].append("✅ Experience includes date ranges")
            else:
                analysis["recommendations"].append("📅 Add date ranges to your work experience")
        else:
            analysis["recommendations"].append("💼 Add detailed work experience")
        
        # Skills Scoring (15 points)
        skills = parsed_data.get('skills', [])
        if skills:
            # Filter technical skills
            tech_skills = [s for s in skills if any(tech in s.lower() for tech in 
                          ['python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 'angular', 'vue', 'node', 'django', 'flask', 'spring', 'git', 'docker', 'kubernetes', 'aws', 'azure', 'gcp'])]
            
            if len(skills) >= 5:
                analysis["skills_score"] = 15
                analysis["strengths"].append(f"✅ {len(skills)} skills identified")
                if tech_skills:
                    analysis["strengths"].append(f"✅ {len(tech_skills)} technical skills found")
            elif len(skills) >= 3:
                analysis["skills_score"] = 10
                analysis["recommendations"].append("🔧 Consider adding more relevant skills")
            else:
                analysis["skills_score"] = 5
                analysis["recommendations"].append("🔧 Add a comprehensive skills section")
        else:
            analysis["recommendations"].append("🔧 Add a skills section highlighting your technical and soft skills")
        
        # Calculate overall score
        analysis["overall_score"] = (
            analysis["basic_info_score"] + 
            analysis["contact_score"] + 
            analysis["education_score"] + 
            analysis["experience_score"] + 
            analysis["skills_score"]
        )
        
        # Add improvement suggestions based on overall score
        if analysis["overall_score"] >= 80:
            analysis["recommendations"].insert(0, "🎉 Excellent resume! Just minor improvements needed.")
        elif analysis["overall_score"] >= 60:
            analysis["recommendations"].insert(0, "👍 Good resume structure. Focus on the recommendations below.")
        else:
            analysis["recommendations"].insert(0, "⚠️ Resume needs significant improvement. Please address the issues below.")
        
        return analysis
    
    def get_keyword_analysis(self, parsed_data):
        """Analyze keywords and suggest improvements"""
        skills = parsed_data.get('skills', [])
        
        # Industry-specific keyword suggestions
        keyword_suggestions = {
            "Software Development": ["Python", "JavaScript", "React", "Node.js", "Git", "Docker", "Kubernetes", "CI/CD", "Agile", "Scrum"],
            "Data Science": ["Python", "R", "Machine Learning", "SQL", "Pandas", "NumPy", "TensorFlow", "PyTorch", "Statistics", "Data Visualization"],
            "Web Development": ["HTML", "CSS", "JavaScript", "React", "Angular", "Vue.js", "Node.js", "Bootstrap", "Responsive Design", "REST API"],
            "DevOps": ["Docker", "Kubernetes", "Jenkins", "AWS", "Azure", "Terraform", "Ansible", "Linux", "CI/CD", "Git"],
            "Database": ["SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Database Design", "Data Modeling", "Performance Tuning"],
            "Mobile Development": ["React Native", "Flutter", "Swift", "Kotlin", "iOS", "Android", "Mobile UI/UX", "App Store"]
        }
        
        missing_keywords = {}
        for category, keywords in keyword_suggestions.items():
            missing = [kw for kw in keywords if kw.lower() not in [s.lower() for s in skills]]
            if len(missing) < len(keywords):  # If some keywords from this category are present
                missing_keywords[category] = missing[:5]  # Top 5 missing keywords
        
        return missing_keywords


def create_score_gauge(score, title):
    """Create a gauge chart for scores"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "yellow"},
                {'range': [80, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig


def create_skills_wordcloud(skills):
    """Create a word cloud from skills"""
    if not skills:
        return None
    
    skills_text = ' '.join(skills)
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(skills_text)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    return fig


def main():
    st.set_page_config(
        page_title="Resume Analyzer & Optimizer",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("📄 Resume Analyzer & Optimizer")
    st.markdown("### Upload your resume and get instant analysis with improvement suggestions!")
    
    # Initialize analyzer
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = ResumeAnalyzer()
    
    # Sidebar
    st.sidebar.header("🎯 Features")
    st.sidebar.markdown("""
    - **Multi-format Support**: PDF, DOCX, TXT
    - **Intelligent Parsing**: Extract structured information
    - **Quality Scoring**: Get detailed accuracy metrics
    - **Improvement Tips**: Actionable recommendations
    - **Keyword Analysis**: Industry-specific suggestions
    - **Visual Analytics**: Charts and insights
    """)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose your resume file",
        type=['pdf', 'docx', 'txt'],
        help="Upload your resume in PDF, DOCX, or TXT format"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        try:
            # Parse the resume
            with st.spinner("🔍 Analyzing your resume..."):
                parsed_data = st.session_state.analyzer.parser.parse_resume(tmp_file_path)
                analysis = st.session_state.analyzer.analyze_resume_quality(parsed_data)
                keyword_analysis = st.session_state.analyzer.get_keyword_analysis(parsed_data)
            
            # Display results
            if "error" in parsed_data:
                st.error(f"❌ Error parsing resume: {parsed_data['error']}")
            else:
                # Main metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("📊 Overall Score", f"{analysis['overall_score']}/100")
                with col2:
                    st.metric("📧 Contact Info", f"{analysis['contact_score']}/20")
                with col3:
                    st.metric("💼 Experience", f"{len(parsed_data.get('experience', []))}")
                with col4:
                    st.metric("🔧 Skills Found", f"{len(parsed_data.get('skills', []))}")
                
                # Score visualization
                st.subheader("📈 Detailed Score Analysis")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Overall score gauge
                    fig_overall = create_score_gauge(analysis['overall_score'], "Overall Resume Score")
                    st.plotly_chart(fig_overall, use_container_width=True)
                
                with col2:
                    # Category scores
                    categories = ['Basic Info', 'Contact', 'Education', 'Experience', 'Skills']
                    scores = [
                        analysis['basic_info_score'],
                        analysis['contact_score'],
                        analysis['education_score'],
                        analysis['experience_score'],
                        analysis['skills_score']
                    ]
                    
                    fig_bar = px.bar(
                        x=categories,
                        y=scores,
                        title="Score Breakdown by Category",
                        color=scores,
                        color_continuous_scale="RdYlGn"
                    )
                    fig_bar.update_layout(showlegend=False)
                    st.plotly_chart(fig_bar, use_container_width=True)
                
                # Extracted Information
                st.subheader("🔍 Extracted Information")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**📋 Basic Information**")
                    st.write(f"**Name:** {parsed_data.get('name', 'Not found')}")
                    st.write(f"**Email:** {parsed_data.get('email', 'Not found')}")
                    st.write(f"**Phone:** {parsed_data.get('phone', 'Not found')}")
                    st.write(f"**LinkedIn:** {parsed_data.get('linkedin', 'Not found')}")
                
                with col2:
                    st.markdown("**📊 Summary Stats**")
                    st.write(f"**Education Entries:** {len(parsed_data.get('education', []))}")
                    st.write(f"**Work Experience:** {len(parsed_data.get('experience', []))}")
                    st.write(f"**Skills Count:** {len(parsed_data.get('skills', []))}")
                    st.write(f"**Languages:** {len(parsed_data.get('languages', []))}")
                
                # Skills Analysis
                if parsed_data.get('skills'):
                    st.subheader("🔧 Skills Analysis")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**Identified Skills:**")
                        skills_df = pd.DataFrame({
                            'Skill': parsed_data['skills'][:20],  # Show top 20
                            'Category': ['Technical' if any(tech in skill.lower() for tech in ['python', 'java', 'javascript', 'sql', 'html', 'css']) else 'Other' for skill in parsed_data['skills'][:20]]
                        })
                        st.dataframe(skills_df, use_container_width=True)
                    
                    with col2:
                        # Skills word cloud
                        st.markdown("**Skills Word Cloud:**")
                        fig_wordcloud = create_skills_wordcloud(parsed_data['skills'])
                        if fig_wordcloud:
                            st.pyplot(fig_wordcloud)
                
                # Recommendations
                st.subheader("💡 Improvement Recommendations")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**✅ Strengths:**")
                    for strength in analysis['strengths']:
                        st.markdown(f"- {strength}")
                
                with col2:
                    st.markdown("**⚠️ Areas to Improve:**")
                    for weakness in analysis['weaknesses']:
                        st.markdown(f"- {weakness}")
                
                # Action items
                st.markdown("**🎯 Action Items:**")
                for i, recommendation in enumerate(analysis['recommendations'], 1):
                    st.markdown(f"{i}. {recommendation}")
                
                # Keyword suggestions
                if keyword_analysis:
                    st.subheader("🔍 Keyword Suggestions")
                    st.markdown("Consider adding these relevant keywords to strengthen your resume:")
                    
                    for category, keywords in keyword_analysis.items():
                        if keywords:
                            st.markdown(f"**{category}:** {', '.join(keywords)}")
                
                # Export options
                st.subheader("💾 Export Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download parsed data as JSON
                    json_data = json.dumps(parsed_data, indent=2, default=str)
                    st.download_button(
                        label="📄 Download Parsed Data (JSON)",
                        data=json_data,
                        file_name=f"resume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                
                with col2:
                    # Download analysis report
                    report = f"""
Resume Analysis Report
=====================
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
File: {uploaded_file.name}

OVERALL SCORE: {analysis['overall_score']}/100

EXTRACTED INFORMATION:
- Name: {parsed_data.get('name', 'Not found')}
- Email: {parsed_data.get('email', 'Not found')}
- Phone: {parsed_data.get('phone', 'Not found')}
- LinkedIn: {parsed_data.get('linkedin', 'Not found')}

STATISTICS:
- Education Entries: {len(parsed_data.get('education', []))}
- Work Experience: {len(parsed_data.get('experience', []))}
- Skills Count: {len(parsed_data.get('skills', []))}
- Languages: {len(parsed_data.get('languages', []))}

STRENGTHS:
{chr(10).join([f"- {strength}" for strength in analysis['strengths']])}

RECOMMENDATIONS:
{chr(10).join([f"- {rec}" for rec in analysis['recommendations']])}

TOP SKILLS:
{chr(10).join([f"- {skill}" for skill in parsed_data.get('skills', [])[:15]])}
"""
                    
                    st.download_button(
                        label="📊 Download Analysis Report",
                        data=report,
                        file_name=f"resume_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
        
        except Exception as e:
            st.error(f"❌ An error occurred while processing your resume: {str(e)}")
        
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
    
    else:
        # Show sample results
        st.info("👆 Upload a resume file to get started!")
        
        st.subheader("📋 What You'll Get:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **🔍 Information Extraction:**
            - Personal details
            - Contact information
            - Education history
            - Work experience
            - Skills and competencies
            """)
        
        with col2:
            st.markdown("""
            **📊 Quality Analysis:**
            - Overall completeness score
            - Section-wise scoring
            - Accuracy metrics
            - Professional formatting check
            """)
        
        with col3:
            st.markdown("""
            **💡 Improvement Tips:**
            - Specific recommendations
            - Keyword suggestions
            - Industry best practices
            - ATS optimization tips
            """)
        
        # Show demo with sample data
        st.subheader("🎯 Sample Analysis")
        sample_scores = [85, 75, 90, 80, 70]
        sample_categories = ['Basic Info', 'Contact', 'Education', 'Experience', 'Skills']
        
        fig_demo = px.bar(
            x=sample_categories,
            y=sample_scores,
            title="Sample Resume Score Breakdown",
            color=sample_scores,
            color_continuous_scale="RdYlGn"
        )
        fig_demo.update_layout(showlegend=False)
        st.plotly_chart(fig_demo, use_container_width=True)


if __name__ == "__main__":
    main()
