from google import genai
from app.core.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

response = client.interactions.create(
    model="gemini-3.6-flash",
    input="Explain what an LLM is in simple terms."
)

print(response.output_text)