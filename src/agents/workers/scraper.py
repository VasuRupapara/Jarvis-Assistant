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
            import urllib.parse
            
            headers = {
                "User-Agent": "JarvisAssistant/1.0 (Local Offline Assistant)"
            }
            
            # 1. Search Wikipedia for the closest article title
            search_url = f"https://en.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(query)}&limit=1&format=json"
            search_resp_raw = requests.get(search_url, headers=headers, timeout=10)
            search_resp_raw.raise_for_status()
            search_resp = search_resp_raw.json()
            
            if not search_resp[1]:
                print(f"[{self.name}] No Wikipedia results found for '{query}'.")
                if self.tts_q:
                    await self.tts_q.put(f"I couldn't find any information on {query}.")
                return
                
            title = search_resp[1][0]
            print(f"[{self.name}] Found article: {title}")
            
            # 2. Fetch the introductory summary text
            summary_url = f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=True&explaintext=True&redirects=1&titles={urllib.parse.quote(title)}&format=json"
            summary_resp_raw = requests.get(summary_url, headers=headers, timeout=10)
            summary_resp_raw.raise_for_status()
            summary_resp = summary_resp_raw.json()
            
            pages = summary_resp.get("query", {}).get("pages", {})
            extracted_text = ""
            for page_id, page_data in pages.items():
                if "extract" in page_data:
                    extracted_text = page_data["extract"]
                    break
                    
            if not extracted_text:
                print(f"[{self.name}] Article was empty.")
                return
                
            # Clean up and limit to a reasonable spoken length (e.g. 300 chars for speech)
            clean_text = extracted_text.replace('\n', ' ').strip()
            print(f"[{self.name}] Extracted text snippet:\n{clean_text[:500]}...\n")
            
            if self.tts_q:
                # Speak the first sentence or up to 200 characters so Jarvis isn't talking for 5 minutes
                speak_text = clean_text[:250]
                if '.' in speak_text:
                    speak_text = speak_text[:speak_text.rfind('.')+1]
                await self.tts_q.put(speak_text)
            
        except Exception as e:
            print(f"[{self.name}] Error during scraping: {e}")
