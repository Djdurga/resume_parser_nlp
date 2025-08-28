@echo off
echo Starting Resume Analyzer Web App...
echo.
echo Open your browser and go to: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.
cd /d "%~dp0"
C:/Users/DURRANI/AppData/Local/Programs/Python/Python313/python.exe -m streamlit run streamlit_app.py
