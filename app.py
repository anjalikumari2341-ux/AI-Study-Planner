"""AI Study Planner - Streamlit Application"""

import streamlit as st
from datetime import datetime, timedelta
import json
import csv
import io
import os
from dotenv import load_dotenv

from pdf_parser import parse_uploaded_file
from ai_service import get_groq_client, analyze_syllabus, generate_study_timetable

# Load environment variables from .env file
load_dotenv()


# Page configuration
st.set_page_config(
    page_title="AI Study Planner",
    page_icon="📚",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .topic-card {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .high-priority {
        border-left: 4px solid #ef4444;
        background-color: #fef2f2;
    }
    .medium-priority {
        border-left: 4px solid #f59e0b;
        background-color: #fffbeb;
    }
    .low-priority {
        border-left: 4px solid #22c55e;
        background-color: #f0fdf4;
    }
    .stProgress > div > div {
        background-color: #667eea;
    }
</style>
""", unsafe_allow_html=True)


def get_priority_class(importance: int) -> str:
    """Return CSS class based on importance score."""
    if importance >= 7:
        return "high-priority"
    elif importance >= 4:
        return "medium-priority"
    return "low-priority"


def get_priority_emoji(importance: int) -> str:
    """Return emoji based on importance score."""
    if importance >= 7:
        return "🔴"
    elif importance >= 4:
        return "🟡"
    return "🟢"


def generate_topics_csv(analysis: dict) -> str:
    """Generate CSV content for topic priorities."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Rank', 'Topic', 'Importance (1-10)', 'Estimated Hours', 'Reason'])
    
    topics = analysis.get('topics', [])
    topics_sorted = sorted(topics, key=lambda x: x.get('importance', 0), reverse=True)
    
    for i, topic in enumerate(topics_sorted, 1):
        writer.writerow([
            i,
            topic.get('name', ''),
            topic.get('importance', ''),
            topic.get('estimated_hours', ''),
            topic.get('reason', '')
        ])
    
    return output.getvalue()


def generate_timetable_csv(timetable: dict) -> str:
    """Generate CSV content for study timetable."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Day', 'Date', 'Topic', 'Duration (hours)', 'Activity', 'Daily Tip'])
    
    for day_plan in timetable.get('schedule', []):
        day_num = day_plan.get('day', '')
        date_str = day_plan.get('date', '')
        tip = day_plan.get('tips', '')
        
        for topic in day_plan.get('topics', []):
            writer.writerow([
                day_num,
                date_str,
                topic.get('name', ''),
                topic.get('duration_hours', ''),
                topic.get('activity', 'Study'),
                tip
            ])
    
    return output.getvalue()


def generate_full_report(analysis: dict, timetable: dict) -> str:
    """Generate a complete study plan report as text."""
    report = []
    report.append("=" * 60)
    report.append("           AI STUDY PLANNER - COMPLETE REPORT")
    report.append("=" * 60)
    report.append("")
    
    # Subject
    report.append(f"Subject: {analysis.get('subject_name', 'Unknown')}")
    report.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    report.append("")
    
    # Topic Priorities
    report.append("-" * 60)
    report.append("TOPIC PRIORITIES (Ranked by Importance)")
    report.append("-" * 60)
    
    topics = analysis.get('topics', [])
    topics_sorted = sorted(topics, key=lambda x: x.get('importance', 0), reverse=True)
    
    for i, topic in enumerate(topics_sorted, 1):
        importance = topic.get('importance', 5)
        priority = "HIGH" if importance >= 7 else "MEDIUM" if importance >= 4 else "LOW"
        report.append(f"")
        report.append(f"{i}. {topic.get('name', 'Unknown')}")
        report.append(f"   Priority: {priority} (Importance: {importance}/10)")
        report.append(f"   Estimated Study Time: {topic.get('estimated_hours', 'N/A')} hours")
        report.append(f"   Why: {topic.get('reason', 'No reason provided')}")
    
    report.append("")
    
    # Timetable
    report.append("-" * 60)
    report.append("STUDY TIMETABLE")
    report.append("-" * 60)
    report.append(f"Total Study Hours: {timetable.get('total_study_hours', 0)}")
    report.append(f"Total Days: {len(timetable.get('schedule', []))}")
    report.append("")
    
    for day_plan in timetable.get('schedule', []):
        report.append(f"DAY {day_plan.get('day', '?')} - {day_plan.get('date', 'Unknown')} ({day_plan.get('total_hours', 0)} hours)")
        for topic in day_plan.get('topics', []):
            activity = topic.get('activity', 'Study')
            report.append(f"  • {topic.get('name', '')} - {topic.get('duration_hours', 0)} hrs ({activity})")
        if day_plan.get('tips'):
            report.append(f"  💡 Tip: {day_plan['tips']}")
        report.append("")
    
    # Study Tips
    if timetable.get('study_tips'):
        report.append("-" * 60)
        report.append("STUDY TIPS")
        report.append("-" * 60)
        for tip in timetable['study_tips']:
            report.append(f"• {tip}")
        report.append("")
    
    # Revision Strategy
    if timetable.get('revision_strategy'):
        report.append("-" * 60)
        report.append("REVISION STRATEGY")
        report.append("-" * 60)
        report.append(timetable['revision_strategy'])
    
    report.append("")
    report.append("=" * 60)
    report.append("Generated by AI Study Planner")
    report.append("=" * 60)
    
    return "\n".join(report)


def display_topic_analysis(analysis: dict):
    """Display the topic analysis results."""
    st.subheader(f"📖 Subject: {analysis.get('subject_name', 'Unknown')}")
    
    topics = analysis.get('topics', [])
    # Sort by importance (highest first)
    topics_sorted = sorted(topics, key=lambda x: x.get('importance', 0), reverse=True)
    
    # Download buttons
    col1, col2 = st.columns([1, 1])
    with col1:
        csv_data = generate_topics_csv(analysis)
        st.download_button(
            label="📥 Download as CSV",
            data=csv_data,
            file_name="topic_priorities.csv",
            mime="text/csv",
            key="download_topics_csv"
        )
    with col2:
        json_data = json.dumps(analysis, indent=2)
        st.download_button(
            label="📥 Download as JSON",
            data=json_data,
            file_name="topic_priorities.json",
            mime="application/json",
            key="download_topics_json"
        )
    
    st.markdown("### 📊 Topics Ranked by Importance")
    
    for i, topic in enumerate(topics_sorted, 1):
        importance = topic.get('importance', 5)
        emoji = get_priority_emoji(importance)
        
        with st.expander(f"{emoji} **{i}. {topic['name']}** (Importance: {importance}/10, Est. {topic.get('estimated_hours', 'N/A')} hours)"):
            st.markdown(f"**Why this matters:** {topic.get('reason', 'No reason provided')}")
            st.progress(importance / 10)


def display_timetable(timetable: dict, analysis: dict = None):
    """Display the generated study timetable."""
    st.subheader("📅 Your Personalized Study Timetable")
    
    # Download buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        csv_data = generate_timetable_csv(timetable)
        st.download_button(
            label="📥 Timetable CSV",
            data=csv_data,
            file_name="study_timetable.csv",
            mime="text/csv",
            key="download_timetable_csv"
        )
    with col2:
        json_data = json.dumps(timetable, indent=2)
        st.download_button(
            label="📥 Timetable JSON",
            data=json_data,
            file_name="study_timetable.json",
            mime="application/json",
            key="download_timetable_json"
        )
    with col3:
        if analysis:
            full_report = generate_full_report(analysis, timetable)
            st.download_button(
                label="📥 Full Report (TXT)",
                data=full_report,
                file_name="study_plan_report.txt",
                mime="text/plain",
                key="download_full_report"
            )
    
    st.markdown("---")
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Study Hours", f"{timetable.get('total_study_hours', 0)} hrs")
    with col2:
        st.metric("Study Days", len(timetable.get('schedule', [])))
    with col3:
        avg_hours = timetable.get('total_study_hours', 0) / max(len(timetable.get('schedule', [])), 1)
        st.metric("Avg Hours/Day", f"{avg_hours:.1f} hrs")
    
    st.markdown("---")
    
    # Display schedule
    schedule = timetable.get('schedule', [])
    
    for day_plan in schedule:
        date_str = day_plan.get('date', 'Unknown')
        day_num = day_plan.get('day', '?')
        
        with st.expander(f"📆 Day {day_num} - {date_str} ({day_plan.get('total_hours', 0)} hours)", expanded=day_num <= 3):
            for topic in day_plan.get('topics', []):
                activity_icon = "📖" if topic.get('activity') == 'Study' else "🔄"
                st.markdown(f"{activity_icon} **{topic['name']}** - {topic.get('duration_hours', 0)} hours ({topic.get('activity', 'Study')})")
            
            if day_plan.get('tips'):
                st.info(f"💡 **Tip:** {day_plan['tips']}")
    
    # Study tips
    if timetable.get('study_tips'):
        st.markdown("---")
        st.markdown("### 💡 Study Tips")
        for tip in timetable['study_tips']:
            st.markdown(f"• {tip}")
    
    # Revision strategy
    if timetable.get('revision_strategy'):
        st.markdown("---")
        st.success(f"**📝 Revision Strategy:** {timetable['revision_strategy']}")


def main():
    """Main application function."""
    st.markdown('<h1 class="main-header">📚 AI Study Planner</h1>', unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>Upload your syllabus and let AI create a personalized study plan</p>", unsafe_allow_html=True)
    
    # Sidebar for API key
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Check for API key in environment/secrets first (hidden from users)
        env_api_key = os.getenv("GROQ_API_KEY", "")
        secrets_api_key = ""
        try:
            secrets_api_key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            pass  # No secrets file
        
        has_configured_key = bool(env_api_key or secrets_api_key)
        
        if has_configured_key:
            # Use the configured key internally (don't show to users)
            api_key = env_api_key or secrets_api_key
            st.success("✅ API key configured")
            st.caption("Using pre-configured API key")
        else:
            # Let users enter their own key
            api_key = st.text_input(
                "Groq API Key", 
                type="password", 
                help="Get your free API key from https://console.groq.com"
            )
        
        st.markdown("---")
        st.markdown("### How it works")
        st.markdown("""
        1. 📤 Upload your syllabus (PDF/TXT)
        2. 📅 Set your exam date
        3. ⏰ Enter daily study hours
        4. 🤖 AI analyzes and creates your plan
        """)
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("Built with Streamlit & Groq AI")
    
    # Check for API key
    if not api_key:
        st.warning("⚠️ Please enter your Groq API key in the sidebar to continue.")
        st.info("Get your free API key at: https://console.groq.com")
        return
    
    # Main input section
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📤 Upload Syllabus")
        uploaded_file = st.file_uploader(
            "Upload your syllabus",
            type=['pdf', 'txt'],
            help="Supported formats: PDF, TXT"
        )
        
        if uploaded_file:
            st.success(f"✅ Uploaded: {uploaded_file.name}")
    
    with col2:
        st.markdown("### 📋 Study Details")
        exam_date = st.date_input(
            "Exam Date",
            value=datetime.now() + timedelta(days=30),
            min_value=datetime.now(),
            help="When is your exam?"
        )
        
        hours_per_day = st.slider(
            "Study Hours Per Day",
            min_value=1.0,
            max_value=12.0,
            value=4.0,
            step=0.5,
            help="How many hours can you study daily?"
        )
    
    st.markdown("---")
    
    # Generate button
    if st.button("🚀 Generate Study Plan", type="primary", use_container_width=True):
        if not uploaded_file:
            st.error("❌ Please upload a syllabus file first!")
            return
        
        try:
            # Initialize client
            client = get_groq_client(api_key)
            
            # Step 1: Parse syllabus
            with st.spinner("📄 Reading your syllabus..."):
                syllabus_text = parse_uploaded_file(uploaded_file)
                if len(syllabus_text) < 50:
                    st.error("❌ Could not extract enough text from the file. Please check the file content.")
                    return
            
            # Step 2: Analyze with AI
            with st.spinner("🤖 AI is analyzing your syllabus..."):
                analysis = analyze_syllabus(client, syllabus_text)
                st.session_state['analysis'] = analysis
            
            # Step 3: Generate timetable
            with st.spinner("📅 Creating your personalized timetable..."):
                timetable = generate_study_timetable(
                    client,
                    analysis.get('topics', []),
                    datetime.combine(exam_date, datetime.min.time()),
                    hours_per_day
                )
                st.session_state['timetable'] = timetable
            
            st.success("✅ Your study plan is ready!")
            
        except json.JSONDecodeError as e:
            st.error(f"❌ Error parsing AI response. Please try again.")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            return
    
    # Display results
    if 'analysis' in st.session_state:
        st.markdown("---")
        tab1, tab2 = st.tabs(["📊 Topic Analysis", "📅 Study Timetable"])
        
        with tab1:
            display_topic_analysis(st.session_state['analysis'])
        
        with tab2:
            if 'timetable' in st.session_state:
                display_timetable(st.session_state['timetable'], st.session_state.get('analysis'))
            else:
                st.info("Generate a study plan to see your timetable.")


if __name__ == "__main__":
    main()
