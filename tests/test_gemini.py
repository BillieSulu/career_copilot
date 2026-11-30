import time
from google import genai
from app.core.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

start = time.perf_counter()

try:
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents="Reply with exactly: Gemini connection successful."
    )

    elapsed = time.perf_counter() - start

    print("Response:", response.text)
    print(f"Time taken: {elapsed:.2f} seconds")

except Exception as exc:
    print("Gemini test failed:", repr(exc))
