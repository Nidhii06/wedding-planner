from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

gemini_model = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai",
)
print(gemini_model.invoke("What is the color of the sky?").content)    

