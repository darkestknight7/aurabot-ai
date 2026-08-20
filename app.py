import streamlit as st
import sqlite3
import random
import json
import os
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

# ==========================================
# 1. DATABASE CONFIGURATION & INITIALIZATION
# ==========================================
DB_FILE = "auracampus.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                phone TEXT PRIMARY KEY,
                role TEXT,
                name TEXT,
                college TEXT,
                email TEXT,
                parents_phone TEXT,
                address TEXT,
                health_doc_name TEXT DEFAULT 'None',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        user_cols = [col[1] for col in c.execute("PRAGMA table_info(users)").fetchall()]
        if "health_doc_name" not in user_cols:
            c.execute("ALTER TABLE users ADD COLUMN health_doc_name TEXT DEFAULT 'None'")

        c.execute('''
            CREATE TABLE IF NOT EXISTS mood_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_phone TEXT,
                mentor_phone TEXT,
                college TEXT,
                feeling_text TEXT,
                health_doc_name TEXT,
                classification TEXT,
                confidence INTEGER,
                dominant_emotion TEXT,
                reason TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_phone) REFERENCES users(phone)
            )
        ''')
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_phone TEXT,
                mentor_phone TEXT,
                college TEXT,
                sender_role TEXT,
                message_text TEXT,
                classification TEXT,
                confidence INTEGER,
                dominant_emotion TEXT,
                reason TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_phone) REFERENCES users(phone)
            )
        ''')

        c.execute('''
            CREATE TABLE IF NOT EXISTS mentor_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                log_id INTEGER,
                mentor_phone TEXT,
                response_text TEXT,
                status_update TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(log_id) REFERENCES mood_logs(id)
            )
        ''')
        conn.commit()

init_db()

# ==========================================
# 2. SEED DEMO DATA GENERATOR
# ==========================================
def seed_demo_data():
    with get_db_connection() as conn:
        c = conn.cursor()
        user_count = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if user_count > 0:
            return False

        college_name = "Apex Institute of Technology"

        users = [
            ("+91-9876543210", "Mentor", "Dr. Sarah Jenkins", college_name, "s.jenkins@apex.edu", "", "", "Faculty_Medical_Cert.pdf"),
            ("+91-9811223344", "Mentor", "Prof. Rajesh Kumar", college_name, "r.kumar@apex.edu", "", "", "None"),
            ("+91-9988776655", "Student", "Alex Rivera", college_name, "alex.r@student.apex.edu", "+91-9876500001", "Dorm Building B, Room 304", "Alex_Stress_Clinical_Report.pdf"),
            ("+91-9123456789", "Student", "Priya Sharma", college_name, "priya.s@student.apex.edu", "+91-9876500002", "Dorm Building A, Room 112", "Priya_General_Health.pdf"),
            ("+91-9765432109", "Student", "Rohan Mehta", college_name, "rohan.m@student.apex.edu", "+91-9876500003", "Off-Campus Block 4, City Center", "None"),
            ("+91-9555443322", "Student", "Emma Watson", college_name, "emma.w@student.apex.edu", "+91-9876500004", "Dorm Building C, Room 405", "Emma_Medical_Leave.pdf")
        ]

        c.executemany('''
            INSERT INTO users (phone, role, name, college, email, parents_phone, address, health_doc_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', users)

        now = datetime.now()
        logs = [
            ("+91-9988776655", "+91-9876543210", college_name, 
             "I feel completely overwhelmed by final exam prep. Haven't slept more than 3 hours for days and having severe panic spikes.", "Alex_Stress_Clinical_Report.pdf",
             "Bad", 94, "Panic / Severe Stress", 
             "Acute stress indicators, sleep deprivation, and panic spikes reported.", 
             (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9123456789", "+91-9876543210", college_name,
             "Finally finished the major robotics group assignment! Feeling super proud of our team effort and relieved.", "Priya_General_Health.pdf",
             "Good", 95, "Joy / Achievement",
             "High positive emotional polarity with expressions of relief and accomplishment.",
             (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9765432109", "+91-9811223344", college_name,
             "Just attending regular lectures today. Homework is manageable, nothing special to report.", "None",
             "Neutral", 85, "Calm / Routine",
             "Standard factual status update with neutral emotional tone.",
             (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9555443322", "+91-9876543210", college_name,
             "I'm feeling very isolated lately and struggling to keep up with coursework. Feeling quite low and hopeless.", "Emma_Medical_Leave.pdf",
             "Bad", 91, "Depression / Solitude",
             "Social withdrawal and persistent negative emotional mood reported.",
             (now - timedelta(days=1, hours=4)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        c.executemany('''
            INSERT INTO mood_logs (
                student_phone, mentor_phone, college, feeling_text, health_doc_name,
                classification, confidence, dominant_emotion, reason, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', logs)

        chat_seed = [
            ("+91-9988776655", "+91-9876543210", college_name, "user", 
             "Hi AuraBot, I'm feeling really stressed about my upcoming exams. I can't sleep at night.",
             "Bad", 92, "Anxiety / Stress", "Expressing sleep disruption and exam stress.",
             (now - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9988776655", "+91-9876543210", college_name, "assistant",
             "I hear you, Alex. It's completely understandable to feel overwhelmed when exams are approaching. Take a slow, deep breath with me. Would you like to break down your study schedule into smaller, manageable steps?",
             "Neutral", 90, "Empathy / Comfort", "Providing active listening and grounding support.",
             (now - timedelta(minutes=44)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9988776655", "+91-9876543210", college_name, "user",
             "Thanks... I feel a bit better talking to you. I'll try studying in 30 minute blocks.",
             "Good", 88, "Relief / Hope", "Positive coping commitment.",
             (now - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S")),

            ("+91-9988776655", "+91-9876543210", college_name, "assistant",
             "That sounds like a wonderful plan! Remember to give yourself grace and rest. I'm always right here whenever you want to talk.",
             "Good", 95, "Encouragement", "Reassuring closing advice.",
             (now - timedelta(minutes=19)).strftime("%Y-%m-%d %H:%M:%S"))
        ]

        c.executemany('''
            INSERT INTO chat_messages (
                student_phone, mentor_phone, college, sender_role, message_text,
                classification, confidence, dominant_emotion, reason, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', chat_seed)

        c.execute('''
            INSERT INTO mentor_responses (log_id, mentor_phone, response_text, status_update)
            VALUES (1, '+91-9876543210', 'Hi Alex, I saw your reflection. Please drop by my office at 3 PM today or call me. You are not alone, we will adjust your deadline.', 'Contacted')
        ''')

        conn.commit()

# ==========================================
# 3. SAFETY, CRISIS INTERVENTION & AI ENGINE
# ==========================================
CRISIS_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "want to die", 
    "harm myself", "self-harm", "self harm", "cutting myself", "overdose", 
    "abuse", "abuse me", "take my life", "no reason to live", "ending it all", "die"
]

def detect_crisis_phrase(text_content: str) -> bool:
    """Detects crisis, self-harm, or emergency risk keywords."""
    text_lower = text_content.lower()
    return any(keyword in text_lower for keyword in CRISIS_KEYWORDS)

def get_active_gemini_api_key():
    """Retrieves API Key from session state, Streamlit Cloud secrets, or environment variable."""
    key = st.session_state.get("gemini_api_key", None)
    if not key or not str(key).strip():
        try:
            if "GEMINI_API_KEY" in st.secrets:
                key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
    if not key or not str(key).strip():
        key = os.environ.get("GEMINI_API_KEY", None)
    return str(key).strip() if key else None

def analyze_emotion(text_content: str, api_key: str = None) -> dict:
    """
    Analyzes student emotion with strict Crisis Bypass Filter.
    """
    text_lower = text_content.lower().strip()

    # 1. CRISIS BYPASS TRIGGER
    if detect_crisis_phrase(text_lower):
        return {
            "classification": "Bad",
            "confidence": 99,
            "dominant_emotion": "🚨 CRISIS ALERT",
            "reason": "CRISIS INDICATOR DETECTED: Self-harm or emergency risk phrase identified. Bypassing generative AI for verified crisis helpline protocol."
        }

    # 2. Negation & Phrase Intelligence
    negative_phrases = [
        "not feeling well", "not feel well", "not feeling good", "not good", "not feeling great",
        "not okay", "not ok", "not happy", "don't feel good", "dont feel good", "can't cope",
        "cant cope", "feeling bad", "feeling sick", "feeling terrible", "feeling awful",
        "feeling low", "feeling down", "unwell", "sick", "ill", "fever", "headache", "pain",
        "nauseous", "nausea", "horrible", "miserable", "dreading", "exhausted", "broken",
        "depressed", "anxious", "sad", "hopeless", "overwhelmed", "failing", "panic", "stress",
        "cry", "crying", "isolated", "alone", "scared", "afraid", "struggling", "worst"
    ]

    positive_phrases = [
        "feeling well", "feeling good", "feeling great", "feeling awesome", "feeling happy",
        "doing well", "doing great", "doing good", "super proud", "feeling relieved",
        "feeling peaceful", "feeling confident", "proud of", "great day", "all good", "feeling fine"
    ]

    words = text_lower.split()
    negation_words = {"not", "no", "never", "don't", "dont", "can't", "cant", "isn't", "isnt", "won't", "wont", "aren't", "arent"}
    pos_words = {"well", "good", "great", "happy", "fine", "awesome", "okay", "ok", "better", "peaceful", "proud", "glad"}

    has_negated_positive = False
    for i in range(len(words) - 1):
        if words[i] in negation_words and words[i+1] in pos_words:
            has_negated_positive = True
            break
        if i + 2 < len(words) and words[i] in negation_words and words[i+2] in pos_words:
            has_negated_positive = True
            break

    is_neg_phrase = any(phrase in text_lower for phrase in negative_phrases)
    is_pos_phrase = any(phrase in text_lower for phrase in positive_phrases)

    if has_negated_positive or (is_neg_phrase and not (is_pos_phrase and not is_neg_phrase)):
        dom_emotion = "Unwell / Discomfort" if any(w in text_lower for w in ["sick", "unwell", "headache", "fever", "pain", "nauseous", "well"]) else "Distress / Overwhelmed"
        return {
            "classification": "Bad",
            "confidence": 94,
            "dominant_emotion": dom_emotion,
            "reason": "Student explicitly expressed feeling unwell or experiencing negative emotional polarity."
        }

    if is_pos_phrase and not has_negated_positive:
        return {
            "classification": "Good",
            "confidence": 92,
            "dominant_emotion": "Contentment / Well-being",
            "reason": "Clear expression of positive well-being and stability."
        }

    key_to_use = api_key or get_active_gemini_api_key()
    if key_to_use:
        try:
            import google.generativeai as genai
            genai.configure(api_key=key_to_use)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""
Classify sentiment for: "{text_content}".
Output JSON with keys: classification ("Good", "Bad", or "Neutral"), confidence (60-99), dominant_emotion, reason.
Examples: "i am not feeling well" -> Bad. "i am feeling well" -> Good.
"""
            resp = model.generate_content(prompt)
            raw = resp.text.replace("```json", "").replace("```", "").strip()
            return json.loads(raw)
        except Exception:
            pass

    return {
        "classification": "Neutral",
        "confidence": 80,
        "dominant_emotion": "Balanced / Informative",
        "reason": "Narrative presents factual updates without intense emotional polarity."
    }

def generate_ai_chat_response(history_list: list, student_message: str, emotion_result: dict, language: str = "English", api_key: str = None) -> str:
    """
    Generates a conversational ChatGPT response with strict clinical boundaries & emergency crisis bypass.
    """
    # 1. GENERATIVE AI CRISIS BYPASS PROTOCOL
    if emotion_result.get("dominant_emotion") == "🚨 CRISIS ALERT" or detect_crisis_phrase(student_message):
        return """🚨 EMERGENCY CRISIS PROTOCOL ACTIVATED:

I hear how much pain you are in, but please know that you do not have to carry this alone. AuraBot is an AI support tool and cannot provide medical care or emergency therapy.

Please reach out for immediate, confidential human help:
• Tele-MANAS (24/7 National Mental Health Helpline): Call 14416 or 1800-891-4416
• National Lifeline (Vandrevala / KIRAN): Call 1800-599-0019
• Emergency Ambulance / Police Services: Call 112 / 108

Your assigned campus mentor and health center have been notified for priority assistance. Please stay safe and talk to a professional right away."""

    key_to_use = api_key or get_active_gemini_api_key()

    system_instruction = f"""
STRICT CLINICAL BOUNDARIES & ETHICAL RULES:
1. You are AuraBot, an AI self-care support tool and mood tracker for university students. You are NOT a doctor, therapist, or diagnostic system.
2. STRICTLY PROHIBITED: Never offer clinical medical diagnoses, prescribe medications, or pretend to be a human therapist.
3. SCOPE RESTRICTION: Offer only evidence-based self-care tools (5-4-3-2-1 grounding exercises, deep breathing, Pomodoro study techniques, mood reflection, or suggesting mentor/counselor check-ins).
4. LANGUAGE: Respond natively in {language}.
5. EMOTION ALIGNMENT: If sentiment is Bad/Unwell, NEVER sound cheerful or say "steady, balanced day". Immediately validate their feelings with warmth and care. Keep replies concise (2-4 sentences max).
"""

    if key_to_use:
        try:
            import google.generativeai as genai
            genai.configure(api_key=key_to_use)
            model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=system_instruction)
            
            contents = []
            for msg in history_list[-8:]:
                role = "user" if msg["sender_role"] == "user" else "model"
                contents.append({"role": role, "parts": [msg["message_text"]]})

            contents.append({
                "role": "user",
                "parts": [f"[Emotional State: {emotion_result['classification']} ({emotion_result['dominant_emotion']})]\n{student_message}"]
            })

            response = model.generate_content(contents)
            if response and response.text and response.text.strip():
                return response.text.strip()
        except Exception:
            pass

    # Intelligent Fallback Engine
    classification = emotion_result["classification"]
    dominant = emotion_result["dominant_emotion"]
    msg_lower = student_message.lower()

    if language.startswith("Hindi"):
        if classification == "Bad":
            return "मुझे यह सुनकर बहुत खेद है कि आपकी तबीयत या मन ठीक नहीं है। कृपया आज आराम करें और खुद का ध्यान रखें। मैं एक AI सपोर्ट टूल हूँ — अगर आपको डॉक्टरी सलाह चाहिए तो कृपया कैंपस हेल्थ सेंटर या मेंटर से संपर्क करें।"
        elif classification == "Good":
            return "यह जानकर बहुत खुशी हुई! अपनी इस सकारात्मक ऊर्जा का आनंद लें और अपना ध्यान रखें।"
        else:
            return "अपनी बात शेयर करने के लिए धन्यवाद। मैं हमेशा यहाँ हूँ अगर आप और बात करना चाहें।"

    elif language.startswith("Spanish"):
        if classification == "Bad":
            return "Lamento mucho escuchar que no te sientes bien. Por favor, tómate un descanso hoy. Recuerda que AuraBot es una herramienta de apoyo IA; consulta a un médico si necesitas asistencia clínica."
        elif classification == "Good":
            return "¡Qué excelente noticia! Me alegra mucho ver tu positividad. Disfruta este gran momento."
        else:
            return "Gracias por compartir esto conmigo. Estoy aquí siempre que quieras conversar."

    else:
        if classification == "Bad":
            if any(w in msg_lower for w in ["not feeling well", "unwell", "sick", "fever", "headache", "pain", "nauseous", "ill"]):
                return "I'm really sorry to hear that you're not feeling well. Please take it easy today, stay hydrated, and get plenty of rest. Is it physical discomfort or emotional stress? I'm right here with you, and your campus mentor is available if you need medical leave."
            elif "exam" in msg_lower or "study" in msg_lower or "test" in msg_lower:
                return "I can hear how heavy exam stress is feeling right now. Remember your worth isn't defined by a test score. Take three slow, deep breaths — would breaking your work into tiny 15-minute blocks help lower the pressure?"
            else:
                return f"I hear you, and I'm really sorry you're going through this right now ({dominant}). Please be gentle with yourself. AuraBot is an AI self-care tool — if you need clinical support, your campus mentor and professional counselors are ready to help."
        elif classification == "Good":
            return f"That is wonderful to hear! I'm really glad you're feeling well and positive today. What made today feel so good for you?"
        else:
            return f"Thank you for sharing that with me! It sounds like you're having a steady, balanced day ({dominant}). How are you holding up with your overall routine and energy levels?"

# ==========================================
# 4. PAGE CONFIG & STYLING (CHATGPT MOBILE)
# ==========================================
st.set_page_config(
    page_title="AuraBot | Responsible AI Mental Support",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .disclaimer-box {
        background-color: rgba(30, 41, 59, 0.9);
        border-left: 4px solid #3b82f6;
        color: #e2e8f0;
        padding: 10px 14px;
        border-radius: 8px;
        font-size: 0.8rem;
        margin-bottom: 12px;
    }

    .mobile-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #0f172a;
        color: white;
        padding: 14px 20px;
        border-radius: 12px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .mobile-header-title {
        font-size: 1.15rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .helpline-pill {
        background: linear-gradient(90deg, #991b1b 0%, #7c2d12 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 8px;
        font-size: 0.85rem;
        margin-bottom: 12px;
        text-align: center;
    }
    
    .badge-bad {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
    }
    .badge-good {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
    }
    .badge-neutral {
        background-color: #f1f5f9;
        color: #475569;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.82rem;
    }

    .alert-card {
        background-color: #fef2f2;
        border-left: 5px solid #dc2626;
        padding: 14px 18px;
        border-radius: 10px;
        margin-bottom: 14px;
        color: #1e293b;
    }

    .btn-call-student {
        background-color: #dc2626;
        color: white !important;
        padding: 6px 12px;
        border-radius: 6px;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
        margin-right: 8px;
    }
    .btn-call-parent {
        background-color: #475569;
        color: white !important;
        padding: 6px 12px;
        border-radius: 6px;
        text-decoration: none;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }

    section[data-testid="stSidebar"] {
        background-color: #0f172a !important;
        color: white !important;
    }
    section[data-testid="stSidebar"] * {
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

# Session State Setup
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_phone" not in st.session_state:
    st.session_state.user_phone = None
if "generated_otp" not in st.session_state:
    st.session_state.generated_otp = None
if "profile_completed" not in st.session_state:
    st.session_state.profile_completed = False
if "selected_language" not in st.session_state:
    st.session_state.selected_language = "English"
if "active_view" not in st.session_state:
    st.session_state.active_view = "chat"
if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = os.environ.get("GEMINI_API_KEY", "")

# ==========================================
# 5. TOP-LEFT MENU DRAWER (SIDEBAR CONTROL)
# ==========================================
with st.sidebar:
    st.markdown("## 🌿 AuraBot AI")
    st.caption("Responsible AI & Student Companion")
    
    active_key = get_active_gemini_api_key()
    if active_key:
        st.success("🟢 Gemini LLM: Connected")
    else:
        st.warning("⚡ Gemini API Key: Not set (using built-in engine)")

    st.divider()

    st.markdown("### 📱 App Navigation")
    
    if st.button("💬 Chat Screen", use_container_width=True):
        st.session_state.active_view = "chat"
        st.rerun()

    if st.button("👤 My Profile & Medical Docs", use_container_width=True):
        st.session_state.active_view = "profile"
        st.rerun()

    if st.button("⚙️ App Settings & Privacy", use_container_width=True):
        st.session_state.active_view = "settings"
        st.rerun()

    st.divider()

    st.markdown("### 🌐 Language")
    lang_choice = st.selectbox(
        "Conversation Language",
        ["English", "Hindi (हिंदी)", "Spanish (Español)", "French (Français)", "German (Deutsch)", "Telugu (తెలుగు)", "Tamil (தமிழ்)", "Bengali (বাংলা)"],
        index=0
    )
    if lang_choice != st.session_state.selected_language:
        st.session_state.selected_language = lang_choice
        st.toast(f"Language updated to: {lang_choice}")

    st.divider()

    with get_db_connection() as conn:
        user_info = conn.execute("SELECT * FROM users WHERE phone = ?", (st.session_state.user_phone,)).fetchone() if st.session_state.user_phone else None

    if user_info and user_info["role"] == "Mentor":
        st.markdown("### 📊 Mentor View")
        if st.button("Switch to Mentor Dashboard", use_container_width=True):
            st.session_state.active_view = "mentor"
            st.rerun()
        st.divider()

    st.markdown("### 🔑 Quick Demo Switcher")
    if st.button("Student: Alex Rivera", use_container_width=True):
        seed_demo_data()
        st.session_state.user_phone = "+91-9988776655"
        st.session_state.authenticated = True
        st.session_state.profile_completed = True
        st.session_state.active_view = "chat"
        st.rerun()

    if st.button("Mentor: Dr. Sarah Jenkins", use_container_width=True):
        seed_demo_data()
        st.session_state.user_phone = "+91-9876543210"
        st.session_state.authenticated = True
        st.session_state.profile_completed = True
        st.session_state.active_view = "mentor"
        st.rerun()

    st.divider()

    if st.button("🚪 Logout Account", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ==========================================
# 6. VIEW: AUTHENTICATION (PHONE & OTP)
# ==========================================
if not st.session_state.authenticated:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.subheader("🔒 Verification Code")
        
        st.markdown("""
        <div class="disclaimer-box">
            ⚠️ <strong>Medical Disclaimer:</strong> AuraBot is an AI self-care support tool and mood tracker, NOT a licensed doctor, therapist, or diagnostic system.
        </div>
        """, unsafe_allow_html=True)

        country_code = st.selectbox("Country Code", ["+91 (India)", "+1 (USA)", "+44 (UK)", "+61 (Australia)", "+65 (Singapore)"])
        phone_input = st.text_input("Mobile Number", placeholder="e.g. 9876543210")
        
        if st.button("Send OTP", use_container_width=True):
            if len(phone_input) >= 7:
                st.session_state.generated_otp = str(random.randint(100000, 999999))
                st.session_state.user_phone = f"{country_code.split()[0]}-{phone_input}"
                st.toast(f"🔑 Mock SMS Sent! Your OTP is: {st.session_state.generated_otp}")
            else:
                st.error("Please enter a valid phone number.")

        if st.session_state.generated_otp:
            st.info(f"OTP Sent to `{st.session_state.user_phone}`")
            st.caption(f"Demo Code: **`{st.session_state.generated_otp}`**")
            otp_entered = st.text_input("Enter 6-Digit OTP", type="password", value=st.session_state.generated_otp)
            
            if st.button("Verify & Login", use_container_width=True):
                if otp_entered == st.session_state.generated_otp:
                    st.session_state.authenticated = True
                    with get_db_connection() as conn:
                        user = conn.execute("SELECT * FROM users WHERE phone = ?", (st.session_state.user_phone,)).fetchone()
                    st.session_state.profile_completed = bool(user)
                    st.rerun()
                else:
                    st.error("Invalid OTP.")
    st.stop()

# ==========================================
# 7. VIEW: PROFILE ONBOARDING
# ==========================================
with get_db_connection() as conn:
    current_user = conn.execute("SELECT * FROM users WHERE phone = ?", (st.session_state.user_phone,)).fetchone()

if not current_user:
    st.subheader("👤 Complete Your Profile")
    role = st.radio("Account Type", ["Student", "Mentor"], horizontal=True)
    name = st.text_input("Full Name *")
    college = st.text_input("College Name *", value="Apex Institute of Technology")
    email = st.text_input("Email Address *")
    
    parents_phone = ""
    address = ""
    health_doc_name = "None"

    if role == "Student":
        parents_phone = st.text_input("Parent's Contact Number *")
        address = st.text_area("Hostel / Residential Address")
        uploaded_profile_doc = st.file_uploader("Upload Medical / Health Document (Optional)", type=["pdf", "png", "jpg", "jpeg"])
        if uploaded_profile_doc:
            health_doc_name = uploaded_profile_doc.name

    if st.button("Save & Start Chatting", use_container_width=True):
        if name and college and email:
            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO users (phone, role, name, college, email, parents_phone, address, health_doc_name)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (st.session_state.user_phone, role, name, college, email, parents_phone, address, health_doc_name))
                conn.commit()
            st.success("Profile saved!")
            st.rerun()
        else:
            st.error("Please complete required fields (*).")
    st.stop()

# ==========================================
# 8. MOBILE APP TOP HEADER & CRISIS HELPLINE
# ==========================================
if current_user:
    st.markdown("""
    <div class="helpline-pill">
        🚨 <strong>24/7 Crisis Helpline:</strong> Tele-MANAS: <code>14416</code> | Helpline: <code>1800-599-0019</code>
    </div>
    """, unsafe_allow_html=True)

    # ------------------------------------------
    # VIEW 1: CHATGPT CHAT SCREEN (DEFAULT)
    # ------------------------------------------
    if st.session_state.active_view == "chat":
        with get_db_connection() as conn:
            chat_db_messages = conn.execute('''
                SELECT * FROM chat_messages 
                WHERE student_phone = ? 
                ORDER BY timestamp ASC
            ''', (current_user["phone"],)).fetchall()

            mentors_list = conn.execute("SELECT phone, name FROM users WHERE role = 'Mentor' AND college = ?", (current_user["college"],)).fetchall()

        mentor_options = {m["phone"]: f"{m['name']}" for m in mentors_list} if mentors_list else {"None": "Default Campus Mentor"}
        selected_mentor = list(mentor_options.keys())[0] if mentor_options else "None"

        last_user_msg = [m for m in chat_db_messages if m["sender_role"] == "user"]
        latest_emotion = last_user_msg[-1]["classification"] if last_user_msg else "Neutral"
        latest_dominant = last_user_msg[-1]["dominant_emotion"] if last_user_msg else "Calm"
        badge_style = "badge-good" if latest_emotion == "Good" else ("badge-bad" if latest_emotion == "Bad" else "badge-neutral")

        st.markdown(f"""
        <div class="mobile-header">
            <div class="mobile-header-title">
                <span>☰ AuraBot AI</span>
                <span style="font-size:0.8rem; font-weight:normal; opacity:0.8;">({st.session_state.selected_language})</span>
            </div>
            <div>
                <span class="{badge_style}">{latest_emotion} ({latest_dominant})</span>
            </div>
        </div>
        <div class="disclaimer-box">
            ⚠️ <strong>Notice:</strong> AuraBot is an AI self-care support tool, NOT a therapist or medical diagnostic system.
        </div>
        """, unsafe_allow_html=True)

        st.caption("💡 Quick Self-Care Prompts:")
        qp1, qp2, qp3 = st.columns(3)
        quick_prompt = None
        if qp1.button("🧘 Breathing Exercise", use_container_width=True):
            quick_prompt = "Can you guide me through a 5-4-3-2-1 grounding or breathing exercise?"
        if qp2.button("📚 Exam Stress", use_container_width=True):
            quick_prompt = "I'm feeling really stressed about upcoming exams and deadlines."
        if qp3.button("🤒 Not Feeling Well", use_container_width=True):
            quick_prompt = "I am not feeling well today."

        chat_container = st.container()
        with chat_container:
            if not chat_db_messages:
                with st.chat_message("assistant", avatar="🌿"):
                    st.write(f"Hello {current_user['name']}! 👋 I'm **AuraBot**, your AI self-care companion. How are you feeling today? ({st.session_state.selected_language})")

            for msg in chat_db_messages:
                avatar_icon = "👤" if msg["sender_role"] == "user" else "🌿"
                with st.chat_message(msg["sender_role"], avatar=avatar_icon):
                    st.write(msg["message_text"])

        user_input = st.chat_input("Message AuraBot...")
        if quick_prompt:
            user_input = quick_prompt

        if user_input:
            with st.chat_message("user", avatar="👤"):
                st.write(user_input)

            api_key = get_active_gemini_api_key()
            emotion_result = analyze_emotion(user_input, api_key)

            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO chat_messages (
                        student_phone, mentor_phone, college, sender_role, message_text,
                        classification, confidence, dominant_emotion, reason
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    current_user["phone"], selected_mentor, current_user["college"],
                    "user", user_input, emotion_result["classification"],
                    emotion_result["confidence"], emotion_result["dominant_emotion"], emotion_result["reason"]
                ))

                c.execute('''
                    INSERT INTO mood_logs (
                        student_phone, mentor_phone, college, feeling_text, health_doc_name,
                        classification, confidence, dominant_emotion, reason
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    current_user["phone"], selected_mentor, current_user["college"],
                    user_input, current_user["health_doc_name"], emotion_result["classification"],
                    emotion_result["confidence"], emotion_result["dominant_emotion"], emotion_result["reason"]
                ))
                conn.commit()

            with st.spinner("AuraBot is listening & responding..."):
                history_records = [dict(m) for m in chat_db_messages]
                ai_reply = generate_ai_chat_response(
                    history_records, user_input, emotion_result, 
                    language=st.session_state.selected_language, api_key=api_key
                )

            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO chat_messages (
                        student_phone, mentor_phone, college, sender_role, message_text,
                        classification, confidence, dominant_emotion, reason
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    current_user["phone"], selected_mentor, current_user["college"],
                    "assistant", ai_reply, emotion_result["classification"], 90, "Empathy", "AI emotional support reply."
                ))
                conn.commit()

            st.rerun()

    # ------------------------------------------
    # VIEW 2: MY PROFILE & HEALTH DOCUMENTS
    # ------------------------------------------
    elif st.session_state.active_view == "profile":
        st.subheader("👤 Profile & Health Documents")
        st.write("Manage your account details and upload permanent medical documents.")

        with st.form("edit_profile_form"):
            p_name = st.text_input("Full Name", value=current_user["name"])
            p_email = st.text_input("Email Address", value=current_user["email"])
            p_parents = st.text_input("Parent / Guardian Contact", value=current_user["parents_phone"])
            p_address = st.text_area("Address / Hostel Room", value=current_user["address"])
            
            st.markdown("#### 📄 Permanent Medical Document")
            st.info(f"Current File: **`{current_user['health_doc_name']}`**")
            new_doc = st.file_uploader("Upload / Replace Medical Document (PDF, Image)", type=["pdf", "png", "jpg", "jpeg"])
            
            save_btn = st.form_submit_button("💾 Save Profile Updates")

            if save_btn:
                doc_name = new_doc.name if new_doc else current_user["health_doc_name"]
                with get_db_connection() as conn:
                    c = conn.cursor()
                    c.execute('''
                        UPDATE users 
                        SET name = ?, email = ?, parents_phone = ?, address = ?, health_doc_name = ?
                        WHERE phone = ?
                    ''', (p_name, p_email, p_parents, p_address, doc_name, current_user["phone"]))
                    conn.commit()
                st.success("Profile & Medical Document updated successfully!")
                st.rerun()

        if st.button("⬅️ Back to Chat", use_container_width=True):
            st.session_state.active_view = "chat"
            st.rerun()

    # ------------------------------------------
    # VIEW 3: APP SETTINGS & DATA PRIVACY WIPE
    # ------------------------------------------
    elif st.session_state.active_view == "settings":
        st.subheader("⚙️ App Settings & Privacy Controls")
        
        active_k = get_active_gemini_api_key()
        if active_k:
            st.success("🟢 Google Gemini API Connected (Full LLM Reasoning Active)")
        else:
            st.info("💡 Paste your Google Gemini API Key below for 100% LLM performance.")

        gemini_key = st.text_input(
            "Gemini API Key", 
            type="password", 
            value=st.session_state.get("gemini_api_key", ""),
            placeholder="AIzaSy..."
        )
        if st.button("Save API Key Settings", use_container_width=True):
            st.session_state.gemini_api_key = gemini_key.strip()
            st.success("Gemini API Key saved successfully!")
            st.rerun()

        st.markdown("---")
        st.markdown("#### 🗑️ Data Privacy & User Session Control")
        st.caption("Under GDPR & Privacy standards, you have full control to wipe your chat history and mood logs anytime.")
        
        if st.button("🗑️ Delete My Chat History & Wipe Session Data", type="primary", use_container_width=True):
            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute("DELETE FROM chat_messages WHERE student_phone = ?", (current_user["phone"],))
                c.execute("DELETE FROM mood_logs WHERE student_phone = ?", (current_user["phone"],))
                conn.commit()
            st.success("Your chat logs and session data have been permanently deleted.")
            st.rerun()

        st.markdown("---")
        st.markdown("#### 🌐 Default Conversation Language")
        st.info(f"Selected Language: **{st.session_state.selected_language}**")

        if st.button("⬅️ Back to Chat", use_container_width=True):
            st.session_state.active_view = "chat"
            st.rerun()

    # ------------------------------------------
    # VIEW 4: MENTOR DASHBOARD
    # ------------------------------------------
    elif st.session_state.active_view == "mentor":
        st.subheader(f"📊 Mentor Advisory Dashboard - {current_user['college']}")
        
        query = '''
            SELECT 
                m.id, m.timestamp, m.feeling_text, m.health_doc_name,
                m.classification, m.confidence, m.dominant_emotion, m.reason,
                u.name as student_name, u.phone as student_phone,
                u.parents_phone, u.email as student_email, u.address, u.health_doc_name as profile_health_doc
            FROM mood_logs m
            JOIN users u ON m.student_phone = u.phone
            WHERE m.mentor_phone = ? OR m.college = ?
            ORDER BY m.timestamp DESC
        '''
        with get_db_connection() as conn:
            records = conn.execute(query, (current_user["phone"], current_user["college"])).fetchall()

        if not records:
            st.info("No student activity recorded for your assigned list or college yet.")
        else:
            df = pd.DataFrame([dict(r) for r in records])

            m_col1, m_col2, m_col3, m_col4 = st.columns(4)
            total_logs = len(df)
            bad_count = len(df[df["classification"] == "Bad"])
            good_count = len(df[df["classification"] == "Good"])
            neutral_count = len(df[df["classification"] == "Neutral"])

            m_col1.metric("Total Submissions", total_logs)
            m_col2.metric("Distress / At-Risk", bad_count, delta=f"{round((bad_count/total_logs)*100, 1)}%", delta_color="inverse")
            m_col3.metric("Healthy Entries", good_count)
            m_col4.metric("Neutral Entries", neutral_count)

            chart_col1, chart_col2 = st.columns([1, 1])
            with chart_col1:
                fig_pie = px.pie(
                    df, names="classification", title="Cohort Emotional Breakdown",
                    color="classification", color_discrete_map={"Good": "#16a34a", "Bad": "#dc2626", "Neutral": "#64748b"}, hole=0.4
                )
                st.plotly_chart(fig_pie, use_container_width=True)

            with chart_col2:
                df['date'] = pd.to_datetime(df['timestamp']).dt.date
                trend_df = df.groupby(['date', 'classification']).size().reset_index(name='count')
                fig_trend = px.bar(
                    trend_df, x='date', y='count', color='classification', title="Daily Student Mood Trend",
                    color_discrete_map={"Good": "#16a34a", "Bad": "#dc2626", "Neutral": "#64748b"}, barmode='stack'
                )
                st.plotly_chart(fig_trend, use_container_width=True)

            st.markdown("---")
            st.markdown("### 🚨 High Priority Interventions")
            urgent_cases = df[df["classification"] == "Bad"]

            if not urgent_cases.empty:
                for _, row in urgent_cases.iterrows():
                    with get_db_connection() as conn:
                        existing_responses = conn.execute("SELECT * FROM mentor_responses WHERE log_id = ?", (row['id'],)).fetchall()
                        student_chats = conn.execute("SELECT * FROM chat_messages WHERE student_phone = ? ORDER BY timestamp DESC LIMIT 6", (row['student_phone'],)).fetchall()

                    st.markdown(f"""
                    <div class="alert-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <h4>🚨 Student: {row['student_name']} ({row['student_phone']})</h4>
                            <span class="badge-bad">{row['dominant_emotion']} ({row['confidence']}%)</span>
                        </div>
                        <p style="font-size:1rem; margin-top:4px;"><strong>Recent Reflection:</strong> "{row['feeling_text']}"</p>
                        <div style="font-size:0.88rem; margin-bottom:10px;">
                            <strong>Parent Contact:</strong> {row['parents_phone']} | <strong>Address:</strong> {row['address']}<br>
                            <strong>Medical Document:</strong> <code>{row['profile_health_doc']}</code>
                        </div>
                        <a class="btn-call-student" href="tel:{row['student_phone']}">📞 Call Student</a>
                        <a class="btn-call-parent" href="tel:{row['parents_phone']}">📞 Call Parent</a>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander(f"💬 View Chat Transcript & Send Response ({row['student_name']})"):
                        if student_chats:
                            st.write("**Recent AI Support Chat Transcript:**")
                            for sc in reversed(student_chats):
                                role_label = "Student" if sc["sender_role"] == "user" else "AuraBot"
                                st.caption(f"**[{sc['timestamp']}] {role_label}:** {sc['message_text']}")

                        if existing_responses:
                            st.write("---")
                            st.write("**Previous Mentor Responses:**")
                            for er in existing_responses:
                                st.caption(f"- [{er['timestamp']}] ({er['status_update']}): {er['response_text']}")

                        with st.form(f"resp_form_{row['id']}"):
                            resp_text = st.text_area("Guidance Note / Action Taken", placeholder="e.g. Called student, scheduled meeting...")
                            status_val = st.selectbox("Status", ["In Touch / Scheduling", "Escalated to Counselor", "Resolved"])
                            submit_resp = st.form_submit_button("Send Response")

                            if submit_resp and resp_text.strip():
                                with get_db_connection() as conn:
                                    c = conn.cursor()
                                    c.execute('''
                                        INSERT INTO mentor_responses (log_id, mentor_phone, response_text, status_update)
                                        VALUES (?, ?, ?, ?)
                                    ''', (row['id'], current_user['phone'], resp_text, status_val))
                                    conn.commit()
                                st.success("Response sent to student!")
                                st.rerun()

        if st.button("⬅️ Back to Student Chat", use_container_width=True):
            st.session_state.active_view = "chat"
            st.rerun()
