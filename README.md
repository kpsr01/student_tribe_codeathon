A Streamlit-based AI chat agent, featuring Google Gemini integration and tools for web search, weather, calculations, Python code execution, and Wikipedia lookup.

## Features
- Conversational AI powered by Google Gemini (via LangChain)
- Web search using SerpAPI
- Real-time weather info via WeatherAPI
- Calculator for math expressions
- Python code execution
- Wikipedia page lookup
- Tool confirmation modal for safe tool usage

## Usage
1. Install requirements:
  - Python 3.8+
  - Streamlit
  - LangChain
  - langchain-google-genai
  - python-dotenv
  - requests
   
  Or install all at once:
  ```bash
  pip install -r requirements.txt
  ```
2. Set up your `.env` file with API keys for Gemini, SerpAPI, and WeatherAPI (in the project root folder)
3. Run the app:
  ```bash
  streamlit run app.py
  ```
4. Chat with the agent and use smart tools interactively

## Environment Variables
Create a `.env` file in the project root with:
```
GEMINI_API_KEY=your_gemini_api_key
SERP_API_KEY=your_serpapi_key
WEATHER_API_KEY=your_weatherapi_key
```
```
app.py            # Streamlit UI and chat logic
gemini_chat.py    # Gemini agent and tool integration
tools.py          # Tool implementations (search, weather, etc.)
requirements.txt  # All requirements listed out for this project
.gitignore        # Ignore .env
```