import urllib.request
import urllib.parse
import json
import os

PHOTOS_DIR = "/Users/yoavsarig/Desktop/Code/yaar-hashirim/artists/photos"
API_URL = "https://he.wikipedia.org/w/api.php"
USER_AGENT = "YaarHashirim/1.0 (educational site; yoavsarig1@gmail.com)"

ARTISTS = [
    ("ehud-manor",      "אהוד_מנור"),
    ("meir-ariel",      "מאיר_אריאל"),
    ("shalom-hanoch",   "שלום_חנוך"),
    ("yehoram-gaon",    "יהורם_גאון"),
    ("natan-yonatan",   "נתן_יונתן"),
    ("yehonatan-gefen", "יהונתן_גפן"),
    ("yair-rozenblum",  "יאיר_רוזנבלום"),
    ("moshe-wilensky",  "משה_וילנסקי"),
    ("avihu-medina",    "אביהו_מדינה"),
    ("bialik",          "חיים_נחמן_ביאליק"),
]

def fetch_image_url(wiki_title):
    params = urllib.parse.urlencode({
        "action": "query",
        "titles": wiki_title,
        "prop": "pageimages",
        "pithumbsize": 400,
        "format": "json",
    })
    url = f"{API_URL}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        thumb = page.get("thumbnail", {})
        if thumb and thumb.get("source"):
            return thumb["source"]
    return None

def download_image(image_url, dest_path):
    req = urllib.request.Request(image_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        content = resp.read()
    with open(dest_path, "wb") as f:
        f.write(content)
    return len(content)

def main():
    for slug, wiki_title in ARTISTS:
        dest = os.path.join(PHOTOS_DIR, f"{slug}.jpg")

        # Skip if already exists
        if os.path.exists(dest):
            print(f"  (skip) {slug} — already exists")
            continue

        # Fetch image URL from MediaWiki API
        try:
            image_url = fetch_image_url(wiki_title)
        except Exception as e:
            print(f"✗ {slug} — API error: {e}")
            continue

        if not image_url:
            print(f"✗ {slug} — no infobox image found on Wikipedia")
            continue

        # Download the image
        try:
            size = download_image(image_url, dest)
            print(f"✓ {slug} — saved ({size:,} bytes)  ← {image_url}")
        except Exception as e:
            print(f"✗ {slug} — download error: {e}")

if __name__ == "__main__":
    main()
