import asyncio
import json
import os
from playwright.async_api import async_playwright

async def scrape_page(context, url):
    print(f"Scraping landing page: {url} ...")
    try:
        page = await context.new_page()
        # Set a standard timeout
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(6000) # Wait for animations/dynamic elements
        
        title = await page.title()
        
        # Get visible text on the page
        body_text = await page.evaluate("() => document.body.innerText")
        
        # Look for buttons and links (possible Checkout or WhatsApp redirection)
        links = await page.evaluate("""() => {
            return Array.from(document.querySelectorAll('a, button')).map(el => {
                const text = (el.innerText || el.textContent || "").trim();
                const href = el.tagName.toLowerCase() === 'a' ? el.getAttribute('href') : '';
                return { text, href };
            }).filter(item => item.text.length > 0);
        }""")
        
        await page.close()
        return {
            "status": "success",
            "title": title,
            "body_text": body_text,
            "links": links
        }
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return {
            "status": "error",
            "error": str(e)
        }

async def main():
    with open("processed_ads.json", "r", encoding="utf-8") as f:
        ads = json.load(f)
        
    # Get unique URLs that are external landing pages
    urls_to_scrape = set()
    for ad in ads:
        link = ad["cta_link"]
        if link and link != "tidak terlihat":
            # Filter out WhatsApp direct links
            if "wa.me" not in link and "api.whatsapp.com" not in link and "whatsapp.com" not in link:
                urls_to_scrape.add(link)
                
    print(f"Found {len(urls_to_scrape)} unique external landing page URLs to scrape.")
    
    scraped_data = {}
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, executable_path="/usr/bin/google-chrome")
        # Set a standard desktop context
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        
        for idx, url in enumerate(urls_to_scrape):
            print(f"[{idx+1}/{len(urls_to_scrape)}] Scraped URLs...")
            res = await scrape_page(context, url)
            scraped_data[url] = res
            # Short delay between requests to be polite
            await asyncio.sleep(2)
            
        await browser.close()
        
    with open("scraped_pages.json", "w", encoding="utf-8") as f:
        json.dump(scraped_data, f, indent=4, ensure_ascii=False)
        
    print(f"Finished scraping. Saved data to scraped_pages.json")

if __name__ == "__main__":
    asyncio.run(main())
