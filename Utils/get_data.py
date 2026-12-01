import aiohttp
from urllib.parse import urlencode

from bs4 import BeautifulSoup

from loguru import logger


async def fetch(session, url):
    async with session.get(url) as response:
        return await response.text()


async def search_error_solutions(query, num_results=5, lang='en'):
    """
    Asynchronously searches the internet for solutions to the given error message.

    Parameters:
    error_message (str): The error message to search for.
    num_results (int): The number of search results to return.
    lang (str): The language code for the search results (e.g., 'en' for English, 'ru' for Russian).

    Returns:
    list: A list of URLs containing solutions to the error message.
    """
    logger.debug("Searching for programming resources in {}", lang)
    google_search_url = "https://www.google.com/search?" + urlencode({"q": query, "hl": lang})

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
        html = await fetch(session, google_search_url)

    soup = BeautifulSoup(html, 'html.parser')
    search_results = soup.find_all('a')

    urls = []
    for link in search_results:
        href = link.get('href')
        if href and 'url?q=' in href:
            url = href.split('url?q=')[1].split('&sa=U')[0]
            if url.startswith('http') and not any(
                    unwanted in url for unwanted in ['webcache', 'maps', 'policies', 'support', 'google']):
                urls.append(url)
                if len(urls) >= num_results:
                    break

    return urls
