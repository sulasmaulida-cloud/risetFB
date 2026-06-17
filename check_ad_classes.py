from bs4 import BeautifulSoup

with open("page_source.html", "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# Find all divs with class "x1plvlek"
card_divs = soup.find_all("div", class_="x1plvlek")
print(f"Number of divs with class 'x1plvlek': {len(card_divs)}")

# Let's inspect the text of the first 3
for idx, div in enumerate(card_divs[:3]):
    print(f"\n--- Div {idx+1} ---")
    text = div.get_text()[:200].replace("\n", " ")
    print(f"Text: {text}")
