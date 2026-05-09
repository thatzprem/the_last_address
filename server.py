from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import boto3
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ES_URL     = os.getenv("ES_URL", "https://3c82ff3c4ef64c4c87e96c60b3a8eb63.us-central1.gcp.cloud.es.io:443")
ES_KEY     = os.getenv("ES_API_KEY", "dWdCUURKNEJqNlp5aTZTZWtVc086NW5PWG5ZRy1wN1lrMWFyTjl6ZVQwZw==")
ES_HEADERS = {"Authorization": f"ApiKey {ES_KEY}", "Content-Type": "application/json"}

bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name=os.getenv("AWS_REGION", "us-east-1"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
)


class ChatRequest(BaseModel):
    input: str
    agent_id: str = "ghost_keeper"


def search_dogs(query: str) -> list:
    q = query.lower()

    should_clauses = [
        {"multi_match": {
            "query": query,
            "fields": ["name^4", "area^2", "story", "fed_by^2", "tags^3"],
            "type": "best_fields",
            "fuzziness": "AUTO",
        }}
    ]

    if re.search(r"\baliv|living|present|still here\b", q):
        should_clauses.append({"term": {"status": {"value": "living", "boost": 5}}})
    if re.search(r"\btemple|priest|holy\b", q):
        should_clauses.append({"terms": {"tags": ["temple"], "boost": 3}})
    if re.search(r"\bnight|guard|graveyard\b", q):
        should_clauses.append({"terms": {"tags": ["guard-dog"], "boost": 3}})
    if re.search(r"\bmatriarch|mother|elder\b", q):
        should_clauses.append({"terms": {"tags": ["matriarch"], "boost": 3}})

    payload = {
        "size": 3,
        "query": {"bool": {"should": should_clauses, "minimum_should_match": 1}},
    }

    resp = requests.post(
        f"{ES_URL}/ghost-atlas/_search",
        json=payload,
        headers=ES_HEADERS,
        timeout=10,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", {}).get("hits", [])
    return [h["_source"] for h in hits]


def compose_eulogy(dog: dict, context: str = "") -> str:
    name  = dog.get("name", "this dog")
    area  = dog.get("area", "Bangalore")
    story = dog.get("story", "")[:200]

    prompt = f"""Compose a 3-4 sentence memorial passage for {name}, a Bangalore community dog
who lived in {area}.

Background: {story}
Additional context: {context if context else "none"}

Style guide:
- Prose of an editorial obituary: specific, grounded, unsentimental
- Mention one concrete detail (a bowl, a gate, a sound, a time of day)
- No clichés like "rainbow bridge" or "forever in our hearts"
- End on a single quiet observation, not a grand statement
- Under 80 words"""

    response = bedrock.converse(
        modelId="anthropic.claude-3-haiku-20240307-v1:0",
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 300},
    )
    return response["output"]["message"]["content"][0]["text"].strip()


@app.post("/chat")
def chat(req: ChatRequest):
    query   = req.input
    q_lower = query.lower()

    is_compose   = bool(re.search(r"write|compose|memorial|eulogy|fresh|tribute", q_lower))
    is_community = bool(re.search(r"who feeds|circle|join|community|feeder|help a dog", q_lower))

    dogs       = search_dogs(query)
    tool_calls = [{"tool": "find_dog", "args": {"query": query}}]
    output     = None

    if is_compose and dogs:
        composed = compose_eulogy(dogs[0], context=query)
        tool_calls.append({"tool": "compose_eulogy", "args": {"dog_name": dogs[0]["name"]}})
        output = composed
    elif is_community and dogs:
        top = dogs[0]
        circle = top.get("fed_by", "community feeders")
        output = (
            f"{top['name']}'s circle is kept by {circle}. "
            f"Click their name on the map to see who — and to join."
        )

    return {
        "tool_calls":     tool_calls,
        "search_results": dogs,
        "output":         output,
    }


@app.get("/health")
def health():
    return {"status": "ok", "index": "ghost-atlas"}
