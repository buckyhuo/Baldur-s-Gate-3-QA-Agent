from langchain.tools import tool
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> list:
    """
    Searches the internet for information about Baldur's Gate 3.
    
    Args:
        query (str): The search query string.
        
    Returns:
        list: A list of search results, each containing title, URL, and snippet.
    """
    try:
        response = tavily_client.search(query, search_depth="advanced")
        
        results = []
        for result in response.get("results", []):
            results.append({
                "title": result.get("title"),
                "url": result.get("url"),
                "snippet": result.get("content")
            })
        
        return results
    except Exception as e:
        return [{"error": f"An error occurred during the search: {str(e)}"}]