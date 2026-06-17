import os
from html.parser import HTMLParser

class MyHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.text_content = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "a" and "href" in attrs_dict:
            self.links.append(attrs_dict["href"])
        elif tag == "img" and "src" in attrs_dict:
            self.images.append(attrs_dict["src"])

    def handle_data(self, data):
        cleaned = data.strip()
        if cleaned:
            self.text_content.append(cleaned)

html_path = "page_source.html"
if not os.path.exists(html_path):
    print("page_source.html not found.")
    exit(1)

with open(html_path, "r", encoding="utf-8") as f:
    html_data = f.read()

parser = MyHTMLParser()
parser.feed(html_data)

print(f"Text length: {sum(len(t) for t in parser.text_content)}")
print("Number of links:", len(parser.links))
print("Number of images:", len(parser.images))

full_text = " ".join(parser.text_content)

# Check for cookie dialog or login prompts
print("Is cookie banner present?", any(x in full_text.lower() for x in ["cookie", "persetujuan cookie", "allow all cookies", "terima semua"]))

# Print the first 2000 characters of the text to see what is on the screen
print("\n--- First 2000 chars of body text ---")
print(full_text[:2000])

# Let's search for specific texts in the HTML
print("\n--- Searching for Ad Card patterns ---")
ad_indicators = ["Active", "Aktif", "Started running on", "Mulai berjalan pada", "Library ID", "ID Perpustakaan", "Sponsored", "Bersponsor"]
for indicator in ad_indicators:
    count = sum(1 for t in parser.text_content if indicator in t)
    print(f"Indicator '{indicator}' matches count: {count}")

# Print some links that look like external websites
print("\n--- External links (first 10) ---")
ext_links = [l for l in parser.links if not l.startswith("#") and "facebook.com" not in l and "instagram.com" not in l]
for l in ext_links[:10]:
    print(l)
