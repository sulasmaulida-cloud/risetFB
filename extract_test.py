import asyncio
from playwright.async_api import async_playwright
import os

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, executable_path="/usr/bin/google-chrome")
        page = await browser.new_page()
        
        with open("page_source.html", "r", encoding="utf-8") as f:
            html_content = f.read()
            
        print("Loading HTML content into page...")
        await page.set_content(html_content, wait_until="domcontentloaded")
        print("HTML content loaded.")
        
        # Evaluate JavaScript to parse the cards (using python raw string)
        data = await page.evaluate(r"""() => {
            const results = [];
            const spans = Array.from(document.querySelectorAll('span, div'));
            const idSpans = spans.filter(el => {
                const text = el.textContent || "";
                return el.childNodes.length === 1 && text.trim().startsWith('Library ID:');
            });
            
            idSpans.forEach((idEl, index) => {
                let card = idEl;
                // Go up 8 levels to reach the ad card container
                for (let i = 0; i < 9; i++) {
                    if (card.parentElement) {
                        card = card.parentElement;
                    }
                }
                
                const cardText = card.innerText || "";
                
                // Let's extract links inside this card
                const links = Array.from(card.querySelectorAll('a')).map(a => ({
                    text: (a.innerText || a.textContent || "").trim(),
                    href: a.getAttribute('href')
                }));
                
                // Let's find images
                const imgs = Array.from(card.querySelectorAll('img')).map(img => img.getAttribute('src'));
                
                results.push({
                    index: index + 1,
                    idText: idEl.textContent.trim(),
                    cardLength: cardText.length,
                    firstLines: cardText.split('\n').slice(0, 15).map(s => s.trim()).filter(Boolean),
                    links: links,
                    imgCount: imgs.length
                });
            });
            
            return results;
        }""")
        
        print(f"Extracted {len(data)} cards.")
        for item in data[:5]:
            print(f"\n--- Card {item['index']} ({item['idText']}) ---")
            print("Lines:")
            for line in item['firstLines']:
                print(f"  {line}")
            print("Links:")
            for link in item['links']:
                if link['text'] or link['href']:
                    print(f"  [{link['text']}] -> {link['href']}")
                
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
