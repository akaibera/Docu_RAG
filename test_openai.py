
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("CHAT_MODEL")

if not api_key:
    raise ValueError("OpenAI API key not found in .env")

llm = ChatOpenAI(
    model=model,
    temperature=0
)

response = llm.invoke(
    "Say hello and introduce yourself as an AI document assistant."
)

print("\nOpenAI connection successful!")
print(response.content)
