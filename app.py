import streamlit as st
import os
import google.generativeai as genai
from gtts import gTTS
import speech_recognition as sr
from streamlit_mic_recorder import mic_recorder
import io
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Page
st.set_page_config(
    page_title="School Voice Assistant",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS STYLING (Child-Friendly) ---
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #E0F7FA; /* Light Cyan */
    }
    
    /* Chat Bubbles */
    .user-bubble {
        background-color: #FFEB3B; /* Yellow */
        color: #000;
        padding: 10px;
        border-radius: 15px;
        margin-bottom: 10px;
        text-align: left;
        display: inline-block;
        max-width: 80%;
    }
    .bot-bubble {
        background-color: #FFFFFF; /* White */
        color: #000;
        padding: 10px;
        border-radius: 15px;
        margin-bottom: 10px;
        text-align: left;
        display: inline-block;
        max-width: 80%;
        border: 2px solid #4FC3F7;
    }
    
    /* Headers */
    h1 {
        color: #01579B;
        font-family: 'Comic Sans MS', 'Chalkboard SE', sans-serif;
        text-align: center;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #B2EBF2;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: #FF9800;
        color: white;
        border-radius: 20px;
        font-weight: bold;
        border: none;
    }
    .stButton>button:hover {
        background-color: #F57C00;
    }
</style>
""", unsafe_allow_html=True)

# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "faq_data" not in st.session_state:
    st.session_state.faq_data = {}

# --- LOAD FAQ ---
def load_faq():
    faq = {}
    try:
        with open("school-faq.txt", "r", encoding="utf-8") as f:
            content = f.read().split("\n\n")
            for block in content:
                lines = block.split("\n")
                if len(lines) >= 2:
                    q = lines[0].replace("Q: ", "").strip().lower()
                    a = lines[1].replace("A: ", "").strip()
                    faq[q] = a
    except FileNotFoundError:
        st.error("FAQ file not found. Please ensure 'school-faq.txt' exists.")
    return faq

st.session_state.faq_data = load_faq()

# --- GEMINI SETUP ---
# Try to get API key from secrets or env
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Check streamlit secrets
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-pro')
else:
    st.warning("⚠️ Gemini API Key missing. AI fallback will not work. Please add GEMINI_API_KEY to .env or Streamlit secrets.")
    model = None

# --- HELPER FUNCTIONS ---

def get_response(query):
    query_lower = query.lower()
    
    # 1. Check FAQ (Simple Keyword Matching)
    best_match = None
    max_score = 0
    
    for q, a in st.session_state.faq_data.items():
        # Simple overlap score
        q_words = set(q.split())
        query_words = set(query_lower.split())
        overlap = len(q_words.intersection(query_words))
        
        if overlap > max_score:
            max_score = overlap
            best_match = a
            
    if best_match and max_score >= 2: # Require at least 2 matching words for confidence
        return best_match
        
    # 2. Fallback to Gemini
    if model:
        try:
            prompt = f"""
            You are a helpful school assistant for a school in Pakistan. 
            Answer the following question in simple Roman Urdu (Urdu written in English alphabet).
            Keep it polite and child-friendly.
            Question: {query}
            """
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Maaf kijiye, main abhi jawab nahi de sakta. (Error: {str(e)})"
    
    return "Maaf kijiye, mujhe iska jawab nahi maloom aur AI connect nahi hai."

def text_to_audio(text):
    try:
        tts = gTTS(text=text, lang='ur') # 'ur' for Urdu, works well for Roman Urdu too usually, or 'en'
        # Save to a bytes buffer
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        return fp
    except Exception as e:
        st.error(f"Audio generation failed: {e}")
        return None

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/school-building.png", width=100)
    st.title("Quick Links")
    
    if st.button("💰 Admission Fee"):
        st.info(st.session_state.faq_data.get("admission fee kitni hai?", "Fee details unavailable."))
    
    if st.button("⏰ School Timing"):
        st.info(st.session_state.faq_data.get("school timing kya hai?", "Timing details unavailable."))
        
    if st.button("📅 Holidays"):
        st.info(st.session_state.faq_data.get("kal chhutti hai?", "Holiday info unavailable."))
        
    if st.button("📍 Location"):
        st.info(st.session_state.faq_data.get("school kahan waqia hai?", "Location unavailable."))
        
    if st.button("📞 Contact"):
        st.info(st.session_state.faq_data.get("contact number kya hai?", "Contact info unavailable."))

# --- MAIN UI ---
st.title("🏫 School Voice Assistant")
st.markdown("### Assalam-o-Alaikum! Ask me anything! 👋")

# Chat Container
chat_container = st.container()

# Input Area
st.markdown("---")
col1, col2 = st.columns([1, 4])

with col1:
    st.write("🎤 **Voice Chat**")
    audio = mic_recorder(
        start_prompt="Click to Speak",
        stop_prompt="Stop Recording",
        just_once=True,
        key='recorder'
    )

with col2:
    user_input = st.text_input("Type your question here...", key="text_input")

# Logic to handle inputs
query = None

# Check Voice Input
if audio:
    # Convert audio bytes to text using SpeechRecognition
    r = sr.Recognizer()
    audio_data = sr.AudioData(audio['bytes'], audio['sample_rate'], audio['sample_width'])
    try:
        # Recognize speech (Urdu/Hindi/English mix)
        query = r.recognize_google(audio_data, language="ur-PK") # Trying Urdu first
        st.success(f"🎧 You said: {query}")
    except sr.UnknownValueError:
        st.warning("Could not understand audio. Please try again.")
    except sr.RequestError:
        st.error("Speech service unavailable.")

# Check Text Input (Priority if both exist, though usually one at a time)
if user_input:
    query = user_input

# Process Query
if query:
    # Add to chat history
    st.session_state.messages.append({"role": "user", "content": query})
    
    # Get Bot Response
    answer = get_response(query)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    
    # Generate Audio for the answer
    audio_fp = text_to_audio(answer)
    if audio_fp:
        st.session_state.latest_audio = audio_fp

# Display Chat History
with chat_container:
    for i, msg in enumerate(st.session_state.messages):
        if msg["role"] == "user":
            st.markdown(f'<div class="user-bubble">👤 <b>You:</b> {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bot-bubble">🤖 <b>Bot:</b> {msg["content"]}</div>', unsafe_allow_html=True)
            # Play audio for the latest message only if it's the last one
            if i == len(st.session_state.messages) - 1 and "latest_audio" in st.session_state:
                st.audio(st.session_state.latest_audio, format='audio/mp3')

# Footer
st.markdown("---")
st.caption("School Assistant Bot - MGSDO Version")
