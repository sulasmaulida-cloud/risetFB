with open("page_source.html", "r", encoding="utf-8") as f:
    html = f.read()

# Let's find where "Library ID" occurs
pos = 0
for idx in range(5):
    pos = html.find("Library ID", pos)
    if pos == -1:
        break
    print(f"\n--- Occurrence {idx+1} (Position {pos}) ---")
    start = max(0, pos - 500)
    end = min(len(html), pos + 1000)
    snippet = html[start:end]
    print(snippet)
    pos += len("Library ID")
