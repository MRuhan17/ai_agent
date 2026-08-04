
import os
import json
import requests
import uvicorn

from fastapi import FastAPI
from langserve import add_routes

from langchain_core.tools import tool
from langchain_core.runnables import RunnableLambda
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

from pydantic import BaseModel, Field


# -----------------------
# Tools
# -----------------------

@tool
def search_movies(genre: str) -> str:
    """Search for Indian movies by genre."""
    movies = {
        "sci-fi": "Cargo, 2.0, Mr. India",
        "comedy": "3 Idiots, Hera Pheri, Munna Bhai M.B.B.S.",
        "action": "RRR, Vikram, Baahubali"
    }
    return movies.get(genre.lower(), "No movies found")


@tool
def change__to_f(temp_c: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return temp_c * 1.8 + 32


@tool
def get_weather(city: str) -> str:
    """Get weather of an Indian city."""

    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo = requests.get(
        geo_url,
        params={
            "name": city,
            "count": 1
        }
    ).json()

    if "results" not in geo:
        return "City not found"

    location = geo["results"][0]

    weather = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,weather_code",
            "temperature_unit": "celsius"
        }
    ).json()["current"]

    return json.dumps({
        "resolved_city": location["name"],
        "temperature_celsius": weather["temperature_2m"],
        "weather_code": weather["weather_code"]
    })


tools = [
    get_weather,
    search_movies,
    change__to_f
]


GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
You are a specialized assistant.
You answer ONLY questions about Indian weather and Indian cinema.

If the question is outside those topics, reply exactly:

I am not authorized to answer questions outside of Indian weather and cinema.
"""
)


class AgentInput(BaseModel):
    input: str = Field(description="User message")


def format_input(x):
    user = x["input"] if isinstance(x, dict) else x.input
    return {
        "messages": [
            ("user", user)
        ]
    }


def extract_output(result):

    if "messages" in result:
        return result["messages"][-1].content

    for v in result.values():
        if isinstance(v, dict):
            if "messages" in v:
                return v["messages"][-1].content

    return str(result)


chain = (
    RunnableLambda(format_input)
    | agent
    | RunnableLambda(extract_output)
).with_types(
    input_type=AgentInput,
    output_type=str
)

app = FastAPI(
    title="Indian Weather Agent"
)


@app.get("/")
def root():
    return {"status": "ok", "service": "Indian Weather Agent"}

add_routes(
    app,
    chain,
    path="/agent"
)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
