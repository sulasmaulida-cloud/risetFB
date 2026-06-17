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
        
        # Evaluate JavaScript to parse the cards with the new robust ancestor search
        data = await page.evaluate(r"""() => {
            const results = [];
            const spans = Array.from(document.querySelectorAll('span'));
            const idSpans = spans.filter(el => {
                const text = el.textContent || "";
                return el.childNodes.length === 1 && text.trim().startsWith('Library ID:');
            });
            
            idSpans.forEach((idEl, index) => {
                let card = idEl;
                let foundCard = false;
                
                // Find parent container that contains both "Library ID" and "See ad details"
                while (card && card.parentElement) {
                    card = card.parentElement;
                    const txt = card.innerText || "";
                    const hasID = txt.includes("Library ID:") || txt.includes("ID Perpustakaan:");
                    const hasDetails = txt.includes("See ad details") || txt.includes("Lihat detail iklan") || txt.includes("See details") || txt.includes("Lihat detail");
                    if (hasID && hasDetails) {
                        foundCard = true;
                        break;
                    }
                }
                
                const cardText = card.innerText || "";
                const lines = cardText.split('\n').map(s => s.trim()).filter(Boolean);
                
                // Extract links
                const links = Array.from(card.querySelectorAll('a')).map(a => ({
                    text: (a.innerText || a.textContent || "").trim(),
                    href: a.getAttribute('href') || ""
                }));
                
                // Try to find the page/brand name
                // Usually the brand name link is the first facebook.com page link that isn't ads or redirect
                const brandLink = links.find(l => l.href.includes("facebook.com/") && !l.href.includes("facebook.com/ads/") && !l.href.includes("facebook.com/l.php"));
                const brandName = brandLink ? brandLink.text : (lines.length > 0 ? lines[0] : "Unknown");
                
                results.push({
                    index: index + 1,
                    idText: idEl.textContent.trim(),
                    brandName: brandName,
                    cardLength: cardText.length,
                    firstLines: lines.slice(0, 10),
                    linksCount: links.length,
                    links: links.slice(0, 5)
                });
            });
            
            return results;
        }""")
        
        print(f"Extracted {len(data)} cards.")
        for item in data[:5]:
            print(f"\n--- Card {item['index']} ({item['idText']}) ---")
            print(f"Brand Name: {item['brandName']}")
            print("First 5 Lines:")
            for line in item['firstLines'][:5]:
                print(f"  {line}")
            print("Links:")
            for link in item['links']:
                print(f"  [{link['text']}] -> {link['href']}")
                
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
