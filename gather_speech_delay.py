import asyncio
import json
import urllib.parse
from playwright.async_api import async_playwright
import os

# Keywords for speech delay in the Indonesian market
KEYWORDS = [
    "speech delay",
    "terlambat bicara",
    "terapi wicara",
    "speech delay anak",
    "anak terlambat bicara",
    "mengatasi speech delay",
    "generos speech delay",
    "vitamin speech delay",
    "mainan speech delay"
]

def unwrap_fb_link(url):
    if not url:
        return ""
    if "l.facebook.com/l.php" in url or "facebook.com/l.php" in url:
        parsed = urllib.parse.urlparse(url)
        query = urllib.parse.parse_qs(parsed.query)
        actual = query.get("u", [None])[0]
        if actual:
            return actual
    return url

async def scrape_keyword(page, keyword):
    encoded_keyword = urllib.parse.quote(keyword)
    # Country: ID (Indonesia), status: active, ad_type: all
    url = f"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ID&q={encoded_keyword}&media_type=all"
    print(f"\nSearching keyword: '{keyword}'...")
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(6000) # Wait for cards to load
        
        # Check if there is a cookie banner and accept it to clear the viewport
        try:
            cookie_buttons = await page.query_selector_all("button")
            for btn in cookie_buttons:
                text = await btn.inner_text()
                if any(x in text for x in ["Accept All", "Allow all cookies", "Terima Semua", "Izinkan semua", "Accept all"]):
                    await btn.click()
                    print("Cookie banner accepted.")
                    await page.wait_for_timeout(1000)
                    break
        except Exception:
            pass
            
        # Scroll down to load more ads (let's do 6 scrolls to load more ads per keyword)
        for scroll_idx in range(6):
            print(f"  Scrolling {scroll_idx + 1}/6...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(3500)
            
        # Extract ad cards via page.evaluate
        cards_data = await page.evaluate(r"""() => {
            const results = [];
            const spans = Array.from(document.querySelectorAll('span'));
            const idSpans = spans.filter(el => {
                const text = el.textContent || "";
                return el.childNodes.length === 1 && text.trim().startsWith('Library ID:');
            });
            
            idSpans.forEach(idEl => {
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
                
                // If not found, use fallback
                if (!foundCard) {
                    card = idEl;
                    for (let i = 0; i < 8; i++) {
                        if (card.parentElement) card = card.parentElement;
                    }
                }
                
                const cardText = card.innerText || "";
                const lines = cardText.split('\n').map(s => s.trim()).filter(Boolean);
                
                // Extract links
                const links = Array.from(card.querySelectorAll('a')).map(a => ({
                    text: (a.innerText || a.textContent || "").trim(),
                    href: a.getAttribute('href') || ""
                }));
                
                // Detail link
                const detailLinkEl = Array.from(card.querySelectorAll('a')).find(a => {
                    const txt = (a.innerText || "").toLowerCase();
                    return txt.includes("see ad details") || txt.includes("lihat detail iklan") || txt.includes("see details") || txt.includes("lihat detail");
                });
                const detailLink = detailLinkEl ? detailLinkEl.getAttribute('href') : "";
                
                // Brand Name link
                const brandLink = links.find(l => l.href.includes("facebook.com/") && !l.href.includes("facebook.com/ads/") && !l.href.includes("facebook.com/l.php"));
                const brandName = brandLink ? brandLink.text : (lines.length > 0 ? lines[0] : "Unknown");
                
                results.push({
                    idText: idEl.textContent.trim(),
                    cardText: cardText,
                    brandName: brandName,
                    lines: lines,
                    links: links,
                    detailLink: detailLink
                });
            });
            return results;
        }""")
        
        print(f"Found {len(cards_data)} raw cards for keyword '{keyword}'")
        return cards_data
        
    except Exception as e:
        print(f"Error scraping '{keyword}': {e}")
        return []

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            executable_path="/usr/bin/google-chrome"
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        page = await context.new_page()
        
        all_ads = {}
        
        for kw in KEYWORDS:
            raw_cards = await scrape_keyword(page, kw)
            for card in raw_cards:
                lib_id = card["idText"].replace("Library ID:", "").replace("ID Perpustakaan:", "").strip()
                if not lib_id:
                    continue
                
                # Unwrap links in card
                unwrapped_links = []
                cta_link = ""
                cta_text = ""
                
                for l in card["links"]:
                    href = unwrap_fb_link(l["href"])
                    text = l["text"]
                    unwrapped_links.append({"text": text, "href": href})
                    
                    # Heuristics to find CTA button link
                    lower_text = text.lower()
                    if any(c in lower_text for c in ["learn more", "apply now", "sign up", "whatsapp", "daftar", "beli", "hubungi", "download", "get offer", "selengkapnya", "kirim pesan", "send message", "hubungi kami"]):
                        cta_link = href
                        cta_text = text.replace("\n", " ")
                
                # Extract copy_utama (captions)
                lines = card["lines"]
                copy_lines = []
                started_copy = False
                
                header_patterns = ["active", "inactive", "library id:", "started running on", "platforms", "sponsored", "bersponsor", "id perpustakaan", "mulai berjalan pada"]
                
                for line in lines:
                    lower_line = line.lower()
                    # Skip header lines
                    if any(p in lower_line for p in header_patterns):
                        continue
                    if line == card["brandName"]:
                        started_copy = True
                        continue
                    
                    # Details link represents the boundary
                    if any(x in lower_line for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail"]):
                        break
                        
                    # Accumulate copy lines
                    copy_lines.append(line)
                
                copy_utama = "\n".join(copy_lines)
                
                # Fallback if copy is empty or too short
                if not copy_utama or len(copy_utama) < 10:
                    copy_utama = card["cardText"]
                
                # Determine platforms
                platforms = []
                if "facebook" in card["cardText"].lower():
                    platforms.append("Facebook")
                if "instagram" in card["cardText"].lower():
                    platforms.append("Instagram")
                if "messenger" in card["cardText"].lower():
                    platforms.append("Messenger")
                if "audience network" in card["cardText"].lower():
                    platforms.append("Audience Network")
                
                if not platforms:
                    platforms = ["Facebook", "Instagram"]
                
                # Determine date
                start_date = "tidak terlihat"
                for line in lines:
                    if "Started running on" in line:
                        start_date = line.replace("Started running on", "").strip()
                    elif "Mulai berjalan pada" in line:
                        start_date = line.replace("Mulai berjalan pada", "").strip()
                
                if lib_id not in all_ads:
                    all_ads[lib_id] = {
                        "lib_id": lib_id,
                        "keyword": kw,
                        "brand": card["brandName"] or "tidak terlihat",
                        "status": "Active",
                        "start_date": start_date,
                        "platforms": ", ".join(platforms),
                        "copy_utama": copy_utama,
                        "cta_text": cta_text or "Learn More",
                        "cta_link": cta_link or "tidak terlihat",
                        "detail_link": f"https://www.facebook.com/ads/library/?id={lib_id}",
                        "cardText": card["cardText"]
                    }
            
            print(f"Total unique ads collected so far: {len(all_ads)}")
            # Delay to avoid overloading
            await asyncio.sleep(3)
                
        # Save raw results
        with open("raw_speech_delay_ads.json", "w", encoding="utf-8") as f:
            json.dump(list(all_ads.values()), f, indent=4, ensure_ascii=False)
        print(f"Scrape complete. Saved {len(all_ads)} unique ads to raw_speech_delay_ads.json")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
