"""AI Service for study plan generation using Groq."""

import json
from datetime import datetime, timedelta
from groq import Groq


def get_groq_client(api_key: str) -> Groq:
    """Initialize Groq client with API key."""
    return Groq(api_key=api_key)


def analyze_syllabus(client: Groq, syllabus_text: str) -> dict:
    """
    Analyze syllabus and extract topics with importance ratings.
    
    Args:
        client: Groq client instance
        syllabus_text: Extracted text from syllabus
        
    Returns:
        Dictionary with topics and their analysis
    """
    prompt = f"""Analyze the following syllabus and extract all topics/chapters. For each topic, provide:
1. Topic name
2. Importance score (1-10, where 10 is most important for exams)
3. Estimated study hours needed
4. Reason why this topic is important or less important

Return the response in this exact JSON format:
{{
    "subject_name": "detected subject name",
    "topics": [
        {{
            "name": "Topic Name",
            "importance": 8,
            "estimated_hours": 5,
            "reason": "Why this topic is important"
        }}
    ]
}}

Syllabus Content:
{syllabus_text}

Return ONLY valid JSON, no additional text."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert academic advisor who analyzes syllabi and helps students prioritize their study. Always respond with valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=4000
    )
    
    response_text = response.choices[0].message.content.strip()
    
    # Clean up response if it has markdown code blocks
    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]
    if response_text.endswith("```"):
        response_text = response_text[:-3]
    
    return json.loads(response_text.strip())


def generate_study_timetable(
    client: Groq,
    topics: list,
    exam_date: datetime,
    hours_per_day: float,
    start_date: datetime = None
) -> dict:
    """
    Generate a detailed study timetable based on topic priorities.
    
    Args:
        client: Groq client instance
        topics: List of topics with importance and estimated hours
        exam_date: Date of the exam
        hours_per_day: Available study hours per day
        start_date: When to start studying (defaults to today)
        
    Returns:
        Dictionary with day-wise study schedule
    """
    if start_date is None:
        start_date = datetime.now()
    
    days_available = (exam_date - start_date).days
    if days_available <= 0:
        days_available = 1
    
    topics_json = json.dumps(topics, indent=2)
    
    prompt = f"""Create a detailed study timetable for a student with the following parameters:

Topics to study (with importance scores and estimated hours):
{topics_json}

Study Parameters:
- Start Date: {start_date.strftime('%Y-%m-%d')}
- Exam Date: {exam_date.strftime('%Y-%m-%d')}
- Days Available: {days_available}
- Study Hours Per Day: {hours_per_day}

Rules for creating the timetable:
1. High importance topics (7-10) should be scheduled earlier and given more time
2. Include revision days before the exam
3. Don't schedule more than {hours_per_day} hours per day
4. Break long topics across multiple days if needed
5. Include short breaks between topics

Return the response in this exact JSON format:
{{
    "total_study_hours": 50,
    "schedule": [
        {{
            "date": "2024-01-15",
            "day": 1,
            "topics": [
                {{
                    "name": "Topic Name",
                    "duration_hours": 2.5,
                    "activity": "Study" or "Revision"
                }}
            ],
            "total_hours": 4.5,
            "tips": "Optional study tip for the day"
        }}
    ],
    "revision_strategy": "Brief description of revision approach",
    "study_tips": ["General tip 1", "General tip 2"]
}}

Return ONLY valid JSON, no additional text."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert study planner who creates efficient and realistic study schedules. Always respond with valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4,
        max_tokens=8000
    )
    
    response_text = response.choices[0].message.content.strip()
    
    # Clean up response if it has markdown code blocks
    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]
    if response_text.endswith("```"):
        response_text = response_text[:-3]
    
    return json.loads(response_text.strip())
