import logging

from langchain.tools import tool
from tavily import TavilyClient
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)




load_dotenv()

tavily_client = TavilyClient()

@tool
def search_web(topic: str) -> str:
    """Search the web for a given topic and return the results"""
    logging.info(f"Searching the web for topic: {topic}")
    return tavily_client.search(topic)

