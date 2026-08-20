# 🌿 AuraCampus | Responsible AI Student Mental Health & Mentor Escalation System

AuraCampus is a Streamlit-powered mental health advisory, AI sentiment tracking, and mentor escalation platform built with strict **Safety, Clinical Guardrails, Data Privacy, and Responsible AI Architecture**.

---

## 🛡️ Responsible AI & Clinical Safety Guardrails

### 1. Safety & Crisis Intervention
- **Generative AI Emergency Bypass**: Keywords associated with self-harm, suicide, or emergency risk (`suicide`, `kill myself`, `end my life`, `abuse`) immediately **bypass generative LLM text generation** to display verified emergency helpline numbers (Tele-MANAS `14416`, National Lifeline `1800-599-0019`) and trigger immediate mentor escalation.
- **Upfront Medical Disclaimer**: Prominently displayed upfront disclaimer stating that AuraBot is an AI self-care support tool and mood tracker, NOT a licensed doctor, therapist, or diagnostic system.

### 2. Conversational Scope & Anti-Diagnosis Boundaries
- **Strict Anti-Diagnosis Rules**: System instructions prohibit prescribing medication, providing medical/clinical diagnoses, or roleplaying as a human doctor.
- **Evidence-Based Self-Care**: Anchors chat interactions to evidence-based self-care tools (5-4-3-2-1 grounding, Pomodoro study techniques, mood reflection, and human mentor handoffs).

### 3. Data Privacy & User Control
- **Data Minimization**: Avoids storing unnecessary PII alongside chat logs.
- **User Data Wipe Control**: Includes a 🗑️ **"Delete My Chat History & Wipe Session Data"** button in Settings allowing students to permanently delete their conversation records and mood logs under GDPR / Privacy standards.

---

## 🛠️ Tech Stack & Architecture

- **Frontend Shell**: Streamlit (Python web framework with ChatGPT Mobile Viewport CSS)
- **AI & LLM Engine**: Google Gemini 1.5 Flash (`google-generativeai`) with Negation-Aware Semantic Fallback Engine
- **Database**: SQLite (`auracampus.db`) using context-managed thread-safe connections
- **Analytics & Data Viz**: Pandas & Plotly Express (Cohort well-being pie charts & daily sentiment trend graphs)

---

## 🚀 Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

3. **Access in Browser**:
   Open [http://localhost:8501](http://localhost:8501)
