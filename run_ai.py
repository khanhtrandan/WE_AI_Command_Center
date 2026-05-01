import asyncio
from google import genai
from google.genai import types
from playwright.async_api import async_playwright

client = genai.Client(api_key='AIzaSyBgeNdOdL89DQZDTqMM6_h0jd5k08jg6Jk')
MODEL_ID = 'gemini-2.0-flash' 

async def run_computer_use_pro():
    async with async_playwright() as p:
        print(f"--- Dang chay che do PRO voi model: {MODEL_ID} ---")
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={'width': 1280, 'height': 800})
        page = await context.new_page()
        
        await page.goto('https://www.google.com')
        
        for i in range(10): # Pro co the chay nhieu buoc hon
            print(f"Buoc {i+1}: AI dang phan tich...")
            # Nen anh JPEG 50% de tiet kiem Token
            screenshot_bytes = await page.screenshot(type='jpeg', quality=50)
            
            try:
                response = client.models.generate_content(
                    model=MODEL_ID,
                    contents=[
                        "Tim Gemini API tren Google",
                        types.Part.from_bytes(data=screenshot_bytes, mime_type='image/jpeg')
                    ],
                    config=types.GenerateContentConfig(
                        tools=[types.Tool(computer_use=types.ComputerUse(
                            environment=types.Environment.ENVIRONMENT_BROWSER
                        ))],
                    )
                )
                
                # Logic xu ly hanh dong giu nguyen nhu cu...
                # (Toi luoc bot de ban de theo doi)
                print("AI dang thuc hien lenh...")
                await asyncio.sleep(2) 

            except Exception as e:
                print(f"Loi: {e}")
                break
        await browser.close()

if __name__ == '__main__':
    asyncio.run(run_computer_use_pro())
