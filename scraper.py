import requests
from bs4 import BeautifulSoup
from pathlib import Path
import json
import time

BASE_SEARCH_URL = "https://eulenspiegel-zeitschrift.de/?s=cartoon+der+Woche"

HEADERS = {"User-Agent": "Mozilla/5.0"}

SAVE_DIR = Path("data/images")
SAVE_DIR.mkdir(parents=True, exist_ok=True)

METADATA_FILE = Path("data/metadata.jsonl")


def get_article_links():
    print("Fetching search results...")
    response = requests.get(BASE_SEARCH_URL, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    links = []

    for a in soup.find_all("a", href=True):
        href = a["href"]

        if "cartoon-der-woche" in href:
            links.append(href)

    # remove duplicates
    links = list(set(links))
    print(f"Found {len(links)} candidate links")
    return links


def is_bad_image(candidate):
    src = candidate.get("src", "").lower()
    alt = candidate.get("alt", "").lower()
    cls = " ".join(candidate.get("class", [])).lower()

    bad_terms = ["logo", "icon", "avatar", "banner"]
    if any(term in src for term in bad_terms):
        return True
    if any(term in alt for term in bad_terms):
        return True
    if "custom-logo" in cls:
        return True

    width = candidate.get("width")
    height = candidate.get("height")
    try:
        if width and height and int(width) < 300:
            return True
    except Exception:
        pass

    return False

def parse_article(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # Title
        title_tag = soup.find("h1")
        title = title_tag.get_text(strip=True) if title_tag else None

        # Date
        date_tag = soup.find("time")
        date = date_tag.get_text(strip=True) if date_tag else None

        img_tag = None

        # 1) Best case: image inside WordPress block figure in article body
        article = soup.find("article")
        if article:
            img_tag = article.select_one("figure.wp-block-image img")

        # 2) Fallback: image inside entry summary/content
        if not img_tag and article:
            img_tag = article.select_one(".cm-entry-summary img")

        # 3) Fallback: any image inside post container, but skip logos
        if not img_tag and article:
            for candidate in article.find_all("img"):
                if is_bad_image(candidate):
                    continue
                src = candidate.get("src", "")
                cls = " ".join(candidate.get("class", []))
                alt = candidate.get("alt", "").lower()

                if "logo" in src.lower() or "custom-logo" in cls.lower() or "logo" in alt:
                    continue

                img_tag = candidate
                break

        if not img_tag:
            return None

        img_url = img_tag.get("src")
        if not img_url:
            return None

        if img_url.startswith("/"):
            img_url = "https://eulenspiegel-zeitschrift.de" + img_url

        caption_tag = None
        parent_figure = img_tag.find_parent("figure")
        if parent_figure:
            caption_tag = parent_figure.find("figcaption")

        caption = caption_tag.get_text(strip=True) if caption_tag else None

        return {
            "title": title,
            "date": date,
            "caption": caption,
            "img_url": img_url,
            "source_url": url
        }

    except Exception as e:
        print(f"Error parsing {url}: {e}")
        return None


def download_image(img_url, filename):
    try:
        response = requests.get(img_url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            with open(filename, "wb") as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"Download error: {e}")
    return False


def run():
    links = get_article_links()

    with open(METADATA_FILE, "a", encoding="utf-8") as f:

        for i, url in enumerate(links):
            print(f"[{i+1}/{len(links)}] Processing {url}")

            data = parse_article(url)

            if not data:
                continue

            # filename from URL
            slug = url.rstrip("/").split("/")[-1]
            filename = SAVE_DIR / f"{slug}.jpg"

            if not filename.exists():
                success = download_image(data["img_url"], filename)
                if not success:
                    continue

            data["image_path"] = str(filename)

            f.write(json.dumps(data, ensure_ascii=False) + "\n")

            time.sleep(1)


if __name__ == "__main__":
    run()