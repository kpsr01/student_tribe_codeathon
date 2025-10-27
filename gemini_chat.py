

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain.tools import tool
from langchain_core.agents import AgentAction, AgentFinish
from langchain.agents import initialize_agent, AgentType
from tools import serp_search, get_weather, calculator, python_interpreter, get_wiki

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SERP_API_KEY = os.getenv("SERP_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

llm = ChatGoogleGenerativeAI(
	model="gemini-2.5-flash",
	google_api_key=GEMINI_API_KEY
)


@tool("Web Search", return_direct=True)
def serp_search_tool(query: str) -> str:
	"""Search Google for up-to-date information using SerpAPI. Input: search query string."""
	tool_msg, result = serp_search(query, SERP_API_KEY)
	return f"{tool_msg}\n{result}"

@tool("Weather", return_direct=True)
def get_weather_tool(city: str) -> str:
	"""Get the current weather for a city using WeatherAPI. Input: city name."""
	tool_msg, result = get_weather(city, WEATHER_API_KEY)
	return f"{tool_msg}\n{result}"

@tool("Calculator", return_direct=True)
def calculator_tool(expression: str) -> str:
	"""Evaluate a math expression. Input: arithmetic expression as a string."""
	tool_msg, result = calculator(expression)
	return f"{tool_msg}\nFinal ans:\n{result}"

@tool("Python Interpreter", return_direct=True)
def python_interpreter_tool(code: str) -> str:
	"""
	Use this tool whenever the user asks to run, test, or generate Python code, or requests a calculation, simulation, or programming task that requires Python.
	Input: Python code as a string. If the user gives a request (not code), generate the appropriate Python code and run it.
	Return the output or result of the code execution.
	"""
	tool_msg, result = python_interpreter(code)
	return f"{tool_msg}\nFinal ans:\n{result}"

@tool("Wikipedia", return_direct=True)
def get_wiki_tool(query: str) -> str:
	"""Get the Wikipedia URL for a topic. Input: topic or query string."""
	tool_msg, result = get_wiki(query)
	# If result is a Wikipedia URL, return as markdown link
	if result.startswith("https://en.wikipedia.org/wiki/"):
		return f"{tool_msg}\n[Wikipedia page for {query}]({result})"
	return f"{tool_msg}\n{result}"


tools = [
	serp_search_tool,
	get_weather_tool,
	calculator_tool,
	python_interpreter_tool,
	get_wiki_tool,
]



agent = initialize_agent(
	tools,
	llm,
	agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
	verbose=False,
	handle_parsing_errors=True,
)


def chat_with_gemini(message: str, history: list):
    try:
        # 1. HANDLE CONFIRMATION (User clicked "Yes")
        if isinstance(message, dict) and message.get("pending_tool_confirm"):
            tool_name = message.get("tool_name")
            tool_input = message.get("tool_input")
            
            # Find the tool function by name
            tool_func = None
            for t in tools:
                if hasattr(t, "name") and t.name == tool_name:
                    tool_func = t
                    break
            
            if tool_func is None:
                return None, f"[Error] Tool '{tool_name}' not found."
            
            try:
                if isinstance(tool_input, dict):
                    result = tool_func(**tool_input)
                else:
                    result = tool_func(tool_input)
                return None, result 
            except Exception as e:
                return None, f"[Tool error] {e}"

        # 2. HANDLE CANCEL (User clicked "No")
        elif isinstance(message, dict) and message.get("pending_tool_cancel"):
            tool_name = message.get("tool_name")
            return None, f"Tool call '{tool_name}' was cancelled by the user."

        core_agent = agent.agent
        
       
        plan = core_agent.plan(intermediate_steps=[], input=message)

        # Case A: The plan is a FINAL ANSWER (no tool needed)
        if isinstance(plan, AgentFinish):
            return None, plan.return_values.get("output", str(plan.log))

        # Case B: The plan is a TOOL CALL (AgentAction)
        if isinstance(plan, AgentAction):
            # The agent wants to call a tool.
            return {
                "pending_tool": True,
                "tool_name": plan.tool,
                "tool_input": plan.tool_input
            }, None

        return None, f"Error: Unexpected plan type received: {type(plan)}"

    except Exception as e:
        return None, f"[Agent error] {e}"