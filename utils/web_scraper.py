from urllib.parse import urlparse
import ipaddress
from newspaper import Article, Config
import socket

def extract_text_from_url(url: str, timeout_seconds: int = 10) -> dict:
    if not is_safe_url(url):
        return {"error": "Invalid URL or requests to private/local networks are forbidden", "title": "", "text": ""}

    config = Config()
    config.request_timeout = timeout_seconds

    try:
        article = Article(url, config=config)
        article.download()
        article.parse()

        if not article.text.strip():
            return {
                "error": "No readable article content extracted. Site may require JavaScript or authentication.",
                "title": article.title or "",
                "text": ""
            }
        return {"title": article.title or "", "text": article.text, "error": None}
    except Exception as e:
        return {"error": f"Failed to extract from URL:{str(e)}", "title": "", "text": ""}

def is_safe_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False

    try:
        ip_addresses = socket.getaddrinfo(parsed.hostname, None)

        for address in ip_addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (socket.gaierror, ValueError):
        return False


if __name__ == "__main__":
    result = extract_text_from_url("https://www.freecodecamp.org/news/what-a-machine-learning-model-is-and-how-to-make-one/")
    print(result)