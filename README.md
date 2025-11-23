# School Voice Assistant (MGSDO Version)

A child-friendly Streamlit chatbot for schools that supports both text and voice interactions. It answers questions using a predefined FAQ list and falls back to Google Gemini AI for other queries.

## Features
- 🎤 **Voice Chat**: Speak to the bot using the microphone.
- 💬 **Text Chat**: Type questions in Roman Urdu or English.
- 🔊 **Audio Responses**: The bot speaks back the answers.
- 🏫 **School FAQ**: Instant answers for fees, timing, holidays, etc.
- 🤖 **AI Powered**: Uses Google Gemini for general queries.
- 🎨 **Child-Friendly UI**: Colorful and easy to use.

## Setup & Installation

### 1. Local Setup
1. Clone this repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file (optional, or use Streamlit secrets later) and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```
4. Run the app:
   ```bash
   streamlit run app.py
   ```

### 2. Deploy to Streamlit Cloud (Free)
1. Push this code to a **GitHub** repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/).
3. Click **"New App"** and select your GitHub repository.
4. In the **"Advanced settings"** (or Secrets section), add your API key:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   ```
5. Click **Deploy**.

## Files
- `app.py`: Main application code.
- `school-faq.txt`: Database of questions and answers.
- `requirements.txt`: Python libraries required.

## Usage
- **Click to Speak**: Click the microphone button and ask "Kal chhutti hai?".
- **Sidebar**: Click buttons for quick info like "Admission Fee".
