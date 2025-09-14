import asyncio
import aiohttp
from typing import List, Optional
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup
from app.core.config import settings


class SearchService:
    """Service for web search functionality"""
    
    def __init__(self):
        self.search_limit = settings.search_results_limit
    
    async def search(self, query: str, num_results: Optional[int] = None) -> List[str]:
        """
        Perform web search and return summarized results
        
        Args:
            query: Search query
            num_results: Number of results to return (default from settings)
            
        Returns:
            List of search result summaries
        """
        if not settings.enable_web_search:
            return []
        
        num_results = num_results or self.search_limit
        
        try:
            # Use DuckDuckGo search as primary method
            results = await self._duckduckgo_search(query, num_results)
            
            if not results:
                # Fallback to simple web scraping if needed
                results = await self._fallback_search(query, num_results)
            
            return results[:num_results]
            
        except Exception as e:
            print(f"Search error: {e}")
            return [f"Search failed: {str(e)}"]
    
    async def _duckduckgo_search(self, query: str, num_results: int) -> List[str]:
        """Perform DuckDuckGo search"""
        try:
            # Run in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None, 
                self._sync_duckduckgo_search, 
                query, 
                num_results
            )
            return results
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []
    
    def _sync_duckduckgo_search(self, query: str, num_results: int) -> List[str]:
        """Synchronous DuckDuckGo search"""
        try:
            search_results = []
            
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=num_results)
                
                for result in results:
                    title = result.get('title', '')
                    snippet = result.get('body', '')
                    url = result.get('href', '')
                    
                    formatted_result = f"Title: {title}\\nURL: {url}\\nSummary: {snippet}"
                    search_results.append(formatted_result)
            
            return search_results
            
        except Exception as e:
            print(f"Sync DuckDuckGo search error: {e}")
            return []
    
    async def _fallback_search(self, query: str, num_results: int) -> List[str]:
        """Fallback search method using direct web scraping"""
        try:
            # This is a simplified fallback - in production, you might want to use
            # other search APIs like Bing, Google Custom Search, or SerpAPI
            
            search_url = f"https://duckduckgo.com/html/?q={query}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(search_url) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_search_results(html, num_results)
            
            return []
            
        except Exception as e:
            print(f"Fallback search error: {e}")
            return []
    
    def _parse_search_results(self, html: str, num_results: int) -> List[str]:
        """Parse search results from HTML"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            results = []
            
            # This is a basic parser and might need adjustment based on
            # the actual HTML structure of the search results
            search_results = soup.find_all('div', class_='result')
            
            for result in search_results[:num_results]:
                try:
                    title_elem = result.find('a', class_='result__a')
                    title = title_elem.text.strip() if title_elem else 'No title'
                    
                    url = title_elem['href'] if title_elem else 'No URL'
                    
                    snippet_elem = result.find('a', class_='result__snippet')
                    snippet = snippet_elem.text.strip() if snippet_elem else 'No description'
                    
                    formatted_result = f"Title: {title}\\nURL: {url}\\nSummary: {snippet}"
                    results.append(formatted_result)
                    
                except Exception as e:
                    continue
            
            return results
            
        except Exception as e:
            print(f"HTML parsing error: {e}")
            return []
    
    async def get_page_content(self, url: str, max_chars: int = 2000) -> str:
        """
        Fetch and extract main content from a web page
        
        Args:
            url: URL to fetch
            max_chars: Maximum characters to return
            
        Returns:
            Extracted text content
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    if response.status == 200:
                        html = await response.text()
                        
                        # Parse with BeautifulSoup
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # Remove script and style elements
                        for script in soup(["script", "style"]):
                            script.decompose()
                        
                        # Get text content
                        text = soup.get_text()
                        
                        # Clean up whitespace
                        lines = (line.strip() for line in text.splitlines())
                        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                        text = ' '.join(chunk for chunk in chunks if chunk)
                        
                        # Truncate if too long
                        if len(text) > max_chars:
                            text = text[:max_chars] + "..."
                        
                        return text
            
            return f"Could not fetch content from {url}"
            
        except Exception as e:
            return f"Error fetching {url}: {str(e)}"
    
    async def enhanced_search(self, query: str, include_content: bool = False) -> List[dict]:
        """
        Enhanced search that can optionally include page content
        
        Args:
            query: Search query
            include_content: Whether to fetch actual page content
            
        Returns:
            List of search results with optional content
        """
        try:
            basic_results = await self.search(query)
            enhanced_results = []
            
            for result in basic_results:
                # Extract URL from result string
                url_start = result.find("URL: ") + 5
                url_end = result.find("\\n", url_start)
                url = result[url_start:url_end] if url_end > url_start else ""
                
                result_dict = {"original": result}
                
                if include_content and url:
                    content = await self.get_page_content(url)
                    result_dict["content"] = content
                
                enhanced_results.append(result_dict)
            
            return enhanced_results
            
        except Exception as e:
            return [{"error": f"Enhanced search failed: {str(e)}"}]