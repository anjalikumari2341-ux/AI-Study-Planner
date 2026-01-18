# 📚 AI Study Planner

An AI-powered study planner that analyzes your syllabus and creates a personalized study timetable with topic priorities.

## Features

- **Syllabus Upload**: Upload PDF or TXT syllabus files
- **AI Analysis**: Automatically extracts topics and rates their importance
- **Priority Ranking**: Shows which topics to focus on and why
- **Smart Timetable**: Generates a day-by-day study schedule prioritizing important topics
- **Study Tips**: Provides personalized study recommendations

## Tech Stack

- **Frontend/Backend**: Streamlit
- **AI**: Groq API (Llama 3.3 70B)
- **PDF Processing**: PyPDF2

## Local Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd AI_Project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Get Groq API Key**
   - Go to https://console.groq.com
   - Sign up for a free account
   - Generate an API key

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

## Deploy to Streamlit Cloud

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Click "New app"
   - Connect your GitHub repository
   - Set main file path: `app.py`

3. **Add Secrets**
   - In Streamlit Cloud dashboard, go to your app settings
   - Click "Secrets"
   - Add your Groq API key (optional - users can also enter their own):
     ```toml
     GROQ_API_KEY = "your-api-key-here"
     ```

## Usage

1. Enter your Groq API key in the sidebar
2. Upload your syllabus (PDF or TXT)
3. Set your exam date
4. Adjust daily study hours
5. Click "Generate Study Plan"
6. View topic priorities and your personalized timetable

## Screenshots

*Coming soon*

## License

MIT License
