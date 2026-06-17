import asyncio
import json
import urllib.parse
from playwright.async_api import async_playwright
import os

# Platforms to search on Facebook Ads Library Indonesia
KEYWORDS = [
    "lynk.id",
    "scalev",
    "orderonline.id",
    "orderhero.id",
    "mayar.link",
    "mayar.id",
    "karyakarsa.com",
    "trakteer.id",
    "ratakan.com",
    "berdu.link",
    "berdu.co",
    "gumroad.com",
    "shopify.com",
    "forms.gle"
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
    # Search ads in Indonesia containing the platform url string
    url = f"https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ID&q={encoded_keyword}&media_type=all"
    print(f"\nSearching platform keyword: '{keyword}'...")
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(6000) # Wait for cards to load
        
        # Accept cookie banner if present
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
            
        # Scroll down to load more ads
        for scroll_idx in range(4):
            print(f"  Scrolling {scroll_idx + 1}/4...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(3500)
            
        # Extract ad cards via page.evaluate using our robust ancestor lookup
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
                
                if (!foundCard) {
                    card = idEl;
                    for (let i = 0; i < 8; i++) {
                        if (card.parentElement) card = card.parentElement;
                    }
                }
                
                const cardText = card.innerText || "";
                const lines = cardText.split('\n').map(s => s.trim()).filter(Boolean);
                
                const links = Array.from(card.querySelectorAll('a')).map(a => ({
                    text: (a.innerText || a.textContent || "").trim(),
                    href: a.getAttribute('href') || ""
                }));
                
                const detailLinkEl = Array.from(card.querySelectorAll('a')).find(a => {
                    const txt = (a.innerText || "").toLowerCase();
                    return txt.includes("see ad details") || txt.includes("lihat detail iklan") || txt.includes("see details") || txt.includes("lihat detail");
                });
                const detailLink = detailLinkEl ? detailLinkEl.getAttribute('href') : "";
                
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
        
        print(f"Found {len(cards_data)} raw cards for platform '{keyword}'")
        return cards_data
        
    except Exception as e:
        print(f"Error scraping platform '{keyword}': {e}")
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
        
        # Search the list of platform keywords
        for kw in KEYWORDS:
            raw_cards = await scrape_keyword(page, kw)
            for card in raw_cards:
                lib_id = card["idText"].replace("Library ID:", "").strip()
                if not lib_id:
                    continue
                
                unwrapped_links = []
                cta_link = ""
                cta_text = ""
                
                for l in card["links"]:
                    href = unwrap_fb_link(l["href"])
                    text = l["text"]
                    unwrapped_links.append({"text": text, "href": href})
                    
                    lower_text = text.lower()
                    if any(c in lower_text for c in ["learn more", "apply now", "sign up", "whatsapp", "daftar", "beli", "hubungi", "download", "get offer", "selengkapnya", "unduh", "dapatkan", "pakai"]):
                        cta_link = href
                        cta_text = text.replace("\n", " ")
                
                lines = card["lines"]
                copy_lines = []
                header_patterns = ["active", "inactive", "library id:", "started running on", "platforms", "sponsored", "bersponsor", "id perpustakaan"]
                
                for line in lines:
                    lower_line = line.lower()
                    if any(p in lower_line for p in header_patterns):
                        continue
                    if line == card["brandName"]:
                        continue
                    if any(x in lower_line for x in ["see ad details", "lihat detail iklan", "see details", "lihat detail"]):
                        break
                    copy_lines.append(line)
                
                copy_utama = "\n".join(copy_lines)
                if not copy_utama or len(copy_utama) < 10:
                    copy_utama = card["cardText"]
                
                platforms = ["Facebook", "Instagram"]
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
            
            print(f"Total unique platform ads collected so far: {len(all_ads)}")
                
        with open("raw_ads_batch4.json", "w", encoding="utf-8") as f:
            json.dump(list(all_ads.values()), f, indent=4, ensure_ascii=False)
        print("Platform scrape complete. Saved to raw_ads_batch4.json")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
