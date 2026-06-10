import os
import anthropic
import requests

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


tools = [
    {
        "name": "get_weather",
        "description": "Get current weather for a city. Use this when the user asks about weather.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. 'London'"}
            },
            "required": ["city"]
        }
    }
]

def get_weather(city):
    geo = requests.get(
        f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
    ).json()
    lat = geo['results'][0]['latitude']
    lon = geo['results'][0]['longitude']
    
    weather = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    ).json()
    
    w = weather['current_weather']
    return f"Weather in {city}: {w['temperature']}°C, windspeed {w['windspeed']} km/h"

print(get_weather("London"))

TOOL_MAP = {"get_weather": get_weather}

def run_agent(user_message):
    messages = [{"role": "user", "content": user_message}]
    
    while True:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            tools=tools,
            messages=messages
        )
        
        if response.stop_reason == "end_turn":
            return next(b.text for b in response.content if b.type == "text")
        
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  [tool call] {block.name}({block.input})")
                    fn = TOOL_MAP[block.name]
                    result = fn(**block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })
            
            messages.append({"role": "user", "content": tool_results})

print(run_agent("What's the weather like in Louisville right now?"))

tools.append({
    "name": "calculate",
    "description": "Evaluate a math expression. Use for any calculations.",
    "input_schema": {
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "Math expression, e.g. '28.8 * 1.8 + 32'"}
        },
        "required": ["expression"]
    }
})

def calculate(expression):
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except:
        return "Could not evaluate expression"

TOOL_MAP["calculate"] = calculate

print(run_agent("What's the weather in Lexington, and what is that temperature in Fahrenheit?"))