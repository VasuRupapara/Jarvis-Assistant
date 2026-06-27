import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

from src.agents.base import BaseAgent

class WebScraperAgent(BaseAgent):
    """An agent that searches the web and extracts text from the first link."""
    
    def __init__(self, name="WebScraper"):
        super().__init__(name)

    async def handle_message(self, message):
        """
        Expects message to be a dict with at least:
        - "query": The search query string
        """
        if not isinstance(message, dict) or "query" not in message:
            print(f"[{self.name}] Invalid message format. Expected dict with 'query'.")
            return
        
        query = message["query"]
        print(f"[{self.name}] Searching for: {query}")
        
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=1))
                
            if not results:
                print(f"[{self.name}] No results found for '{query}'.")
                return
                
            first_link = results[0].get("href")
            print(f"[{self.name}] Found link: {first_link}")
            
            if not first_link:
                print(f"[{self.name}] Result did not contain a valid link.")
                return

            response = requests.get(first_link, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            text_content = soup.get_text(separator=" ", strip=True)
            
            # Limit to max 2000 characters
            extracted_text = text_content[:2000]
            print(f"[{self.name}] Extracted text snippet:\n{extracted_text}...\n")
            
        except Exception as e:
            print(f"[{self.name}] Error during scraping: {e}")
