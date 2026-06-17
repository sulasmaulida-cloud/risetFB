from bs4 import BeautifulSoup
import os

with open("page_source.html", "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# Find the first element containing "Library ID:"
id_element = None
for el in soup.find_all(text=True):
    if "860776673058052" in el:
        id_element = el
        break

if not id_element:
    print("Could not find Library ID text in page_source.html")
    exit(1)

print("--- Tracing Parent Chain ---")
current = id_element
for level in range(15):
    parent = current.parent
    if not parent:
        print("Reached root.")
        break
    
    # print information about parent
    classes = parent.get("class", [])
    style = parent.get("style", "")
    tag = parent.name
    
    print(f"Level {level+1}: Tag='{tag}', Classes={classes}, Style='{style[:100]}'")
    
    # Let's see if we print a bit of its content
    text_preview = parent.get_text()[:150].replace("\n", " ")
    print(f"         Text Preview: {text_preview}...")
    current = parent
