import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        # Launch browser. We use channel="chrome" or default chromium.
        # Since google-chrome is installed, let's try launching chrome or normal chromium.
        browser = await p.chromium.launch(
            headless=True,
            executable_path="/usr/bin/google-chrome"
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        # Format the Facebook Ads Library search URL
        # Country: Indonesia (ID), Active Status: Active, Ad Type: All, Query: kursus online
        url = "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ID&q=kursus%20online&media_type=all"
        print(f"Opening URL: {url}")
        
        try:
            await page.goto(url, wait_until="networkidle", timeout=60000)
            print("Page loaded successfully.")
            
            # Wait for some time to make sure dynamic content loads
            await page.wait_for_timeout(5000)
            
            # Print page title
            title = await page.title()
            print(f"Page Title: {title}")
            
            # Check if there's any sign of being blocked or if the search input/results are visible
            body_text = await page.inner_text("body")
            print(f"Length of body text: {len(body_text)}")
            if "Robot" in body_text or "captcha" in body_text.lower():
                print("[WARNING] Might be blocked by CAPTCHA/Robot detection.")
            
            # Let's take a screenshot to inspect
            await page.screenshot(path="fb_ads_library_test.png")
            print("Screenshot saved to fb_ads_library_test.png")
            
            # Let's look for search results. 
            # In FB Ads Library, cards representing ads usually have specific classes or structures.
            # Let's count divs or specific test ID elements.
            # Usually, ad cards have some common containers.
            # Let's see if we can find elements.
            html_content = await page.content()
            with open("page_source.html", "w", encoding="utf-8") as f:
                f.write(html_content)
            print("Saved page source to page_source.html")
            
        except Exception as e:
            print(f"Error occurred: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
