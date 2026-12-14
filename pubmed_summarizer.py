
import json
import os
import sys
import time
import requests

from requests.exceptions import (
    Timeout,
    ConnectionError,
    HTTPError,
    RequestException
)

# ==========================================
# CONFIGURATION
# ==========================================

# Temporary local mock API for testing
API_URL = "http://192.168.1.100:8000/v1/chat/completions"
MODEL = "meta-llama/Llama-3.3-70B-Instruct"

INPUT_FILE = "pubmed_data.json"
OUTPUT_FILE = "pubmed_summaries.json"

API_KEY = os.getenv("OPENAI_API_KEY", "")

# 5 seconds to connect, 90 seconds to receive data
TIMEOUT = (5, 90)


# ==========================================
# LOAD JSON DATA
# ==========================================

def load_articles():

    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            data = data.get("articles", [])

        if not isinstance(data, list):
            print("Invalid JSON structure.")
            return []

        return data

    except FileNotFoundError:
        print(f"Input file not found: {INPUT_FILE}")
        return []

    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Error loading JSON: {error}")
        return []


# ==========================================
# CLEAN ARTICLE DATA
# ==========================================


def clean_article(article):

    if not isinstance(article, dict):
        return None, "Invalid article format."

    # Clean article ID
    article_id = article.get("id")
    if article_id is None or not str(article_id).strip():
        article_id = "Unknown"
    else:
        article_id = str(article_id).strip()

    # Clean title
    title = (
        article.get("ArticleTitle")
        or article.get("title")
        or article.get("article_title")
    )

    if not isinstance(title, str) or not title.strip():
        title = "Title unavailable"
    else:
        title = title.strip()

    # Extract abstract
    abstract = (
        article.get("abstract_text")
        or article.get("Abstract")
        or article.get("abstract")
        or article.get("abstractText")
    )

    if not isinstance(abstract, str) or not abstract.strip():
        return None, "Missing or invalid abstract."

    # Clean authors
    authors = article.get("authorList") or article.get("authors") or []

    if isinstance(authors, str):
        authors = [authors]

    if not isinstance(authors, list):
        authors = []

    authors = [
        author.strip()
        for author in authors
        if isinstance(author, str) and author.strip()
    ]

    return {
        "id": article_id,
        "title": title,
        "abstract": abstract.strip(),
        "authors": authors
    }, None

# ==========================================
# SUMMARIZE ARTICLE USING AI API
# ==========================================

def summarize_article(article):

    headers = {
        "Content-Type": "application/json"
    }

    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": (
                    "Summarize the clinical outcome of this study "
                    "in one sentence.\n\n"
                    f"Title: {article['title']}\n"
                    f"Abstract: {article['abstract']}"
                )
            }
        ],
        "temperature": 0.2,
        "max_tokens": 120,
        "stream": False
    }

    max_retries = 3

    for attempt in range(1, max_retries + 1):

        try:
            response = requests.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

            response.raise_for_status()

            result = response.json()

            summary = result["choices"][0]["message"]["content"]

            if not isinstance(summary, str) or not summary.strip():
                raise ValueError("Empty summary returned by API.")

            return summary.strip(), None

        except (Timeout, ConnectionError) as error:

            if attempt == max_retries:
                return None, (
                    f"API unavailable after {max_retries} attempts: {error}"
                )

            wait_time = 2 ** attempt

            print(
                f"Attempt {attempt} failed. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

        except requests.HTTPError as error:

            status_code = response.status_code

            if status_code in (429, 500, 502, 503, 504) and attempt < max_retries:

                wait_time = 2 ** attempt

                print(
                    f"Server returned {status_code}. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)
                continue

            return None, f"HTTP error: {error}"

        except (ValueError, KeyError, IndexError, TypeError):
            return None, "Invalid or unexpected API response."

        except RequestException as error:
            return None, f"Request failed: {error}"

    return None, "Maximum retry attempts exceeded."


# ==========================================
# MAIN PROCESS
# ==========================================

def main():

    print("Starting PubMed Article Summarizer...\n")

    articles = load_articles()

    if not articles:
        print("No articles to process.")
        return

    results = []

    for index, raw_article in enumerate(articles, start=1):

        print(f"Processing article {index}/{len(articles)}")

        article, error = clean_article(raw_article)

        if error:
            print(error)

            results.append({
                "article_number": index,
                "status": "skipped",
                "error": error
            })

            continue

        summary, error = summarize_article(article)

        if error:
            print(error)

            results.append({
                "id": article["id"],
                "title": article["title"],
                "status": "failed",
                "error": error
            })

        else:
            print("Summary:", summary)

            results.append({
                "id": article["id"],
                "title": article["title"],
                "status": "success",
                "summary": summary
            })

        time.sleep(0.5)

    try:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4, ensure_ascii=False)

        print(f"\nResults saved to {OUTPUT_FILE}")

    except OSError as error:
        print(f"Could not save results: {error}")


if __name__ == "__main__":
    main()
