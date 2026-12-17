import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""

MODEL = "gemini-3.7-flash"

question = " ".join(sys.argv[1:]) or "How do I add a YouTube video?"
client = genai.Client()
resp = client.models.generate_content(
    model=MODEL,
    contents=question,
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[types.Tool(file_search=types.FileSearch(
            file_search_store_names=[os.environ["FILE_SEARCH_STORE"]]
        ))],
    ),
)
print(resp.text)