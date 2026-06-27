import requests
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS

from src.agents.base import BaseAgent

class WebScraperAgent(BaseAgent):
    """An agent that searches the web and extracts text from the first link."""
    
    def __init__(self, name="WebScraper", tts_q=None):
        super().__init__(name, tts_q=tts_q)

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
            from bs4 import BeautifulSoup
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            
            # Use DuckDuckGo Lite which has no javascript and is extremely robust to scrape
            data = {"q": query}
            search_url = "https://lite.duckduckgo.com/lite/"
            resp = requests.post(search_url, headers=headers, data=data, timeout=10)
            resp.raise_for_status()
            
            soup = BeautifulSoup(resp.text, "html.parser")
            results = []
            for td in soup.find_all("td", class_="result-snippet"):
                results.append(td.get_text(strip=True))
                
            if not results:
                print(f"[{self.name}] No web search results found for '{query}'.")
                if self.tts_q:
                    await self.tts_q.put(f"I couldn't find any information on {query}.")
                return
                
            # Combine top 3 snippets for a better summary
            extracted_text = " ".join(results[:3])
            
            print(f"[{self.name}] Extracted text snippet:\n{extracted_text[:500]}...\n")
            
            if self.tts_q:
                # Speak up to 300 characters
                speak_text = extracted_text[:300]
                if '.' in speak_text:
                    speak_text = speak_text[:speak_text.rfind('.')+1]
                await self.tts_q.put(f"Here is what I found on the web: {speak_text}")
            
        except Exception as e:
            print(f"[{self.name}] Error during scraping: {e}")
