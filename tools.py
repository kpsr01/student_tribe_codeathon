import os
import requests
from dotenv import load_dotenv

def serp_search(query: str, api_key: str, num: int = 3):
    tool_msg = f"[Tool] [Web Search] Using SerpAPI Web Search tool for query: {query}"
    url = "https://serpapi.com/search.json"
    params = {
        "q": query,
        "api_key": api_key,
        "engine": "google",
        "num": num
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    results = response.json().get("organic_results", [])
    snippets = [item["snippet"] for item in results if "snippet" in item]
    return tool_msg, "\n".join(snippets)

def get_weather(city: str, api_key: str):
    tool_msg = f"[Tool] [Weather] Using Weather API tool for city: {city}"
    url = f"http://api.weatherapi.com/v1/current.json"
    params = {
        "key": api_key,
        "q": city,
        "aqi": "no"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    location = data["location"]["name"]
    country = data["location"]["country"]
    temp = data["current"]["temp_c"]
    condition = data["current"]["condition"]["text"]
    return tool_msg, f"Weather in {location}, {country}: {condition}, {temp}°C"

def calculator(expression: str) -> tuple:
    tool_msg = f"[Tool] [Calculator] Evaluating expression: {expression}"
    try:
        if not all(c in "0123456789+-*/(). " for c in expression):
            return tool_msg, "Invalid characters in expression."
        result = eval(expression, {"__builtins__": None}, {})
        return tool_msg, str(result)
    except Exception as e:
        return tool_msg, f"Calculation error: {e}"

def python_interpreter(code: str) -> tuple:
    tool_msg = f"[Tool] [Python Interpreter] Executing Python code: {code}"
    import io
    import contextlib
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            exec(code, {"__builtins__": __builtins__})
    except Exception as e:
        return tool_msg, f"Python execution error: {e}\nOutput so far:\n{output.getvalue()}"
    return tool_msg, output.getvalue() or "(No output)"

def get_wiki(query: str) -> tuple:
    tool_msg = f"[Tool] [Wikipedia] Fetching Wikipedia URL for: {query}"
    api_url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": query,
        "utf8": 1
    }
    headers = {"User-Agent": "StudentTribeBot/1.0 (https://studenttribe.example.com)"}
    try:
        response = requests.get(api_url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            return tool_msg, "No Wikipedia page found for that query."
        page_title = search_results[0]["title"].replace(" ", "_")
        url = f"https://en.wikipedia.org/wiki/{page_title}"
        return tool_msg, url
    except Exception as e:
        return tool_msg, f"Wikipedia lookup error: {e}"

if __name__ == "__main__":
    load_dotenv()
    # Weather