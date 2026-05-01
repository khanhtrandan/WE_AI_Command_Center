from fastapi import FastAPI, WebSocket
from google import genai
from google.genai import types
from playwright.async_api import async_playwright
import asyncio
import base64
import uvicorn

app = FastAPI()
client = genai.Client(api_key='AIzaSyBgeNdOdL89DQZDTqMM6_h0jd5k08jg6Jk')

@app.websocket("/ws/agent")
async def agent_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("--- UI da ket noi voi Agent ---")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={'width': 1280, 'height': 800})
        page = await context.new_page()
        
        try:
            while True:
                # Doi tin hieu tu giao dien (Next.js)
                data = await websocket.receive_json()
                user_prompt = data.get("prompt")
                print(f"Nhan yeu cau: {user_prompt}")

                await page.goto('https://www.google.com')
                
                for i in range(5):
                    # Chup anh va gui ve UI
                    screenshot = await page.screenshot(type='jpeg', quality=50)
                    encoded_image = base64.b64encode(screenshot).decode('utf-8')
                    await websocket.send_json({"type": "screenshot", "data": encoded_image})
                    
                    # Goi Gemini 2.0
                    response = client.models.generate_content(
                        model='gemini-2.0-flash',
                        contents=[user_prompt, types.Part.from_bytes(data=screenshot, mime_type='image/jpeg')],
                        config=types.GenerateContentConfig(
                            tools=[types.Tool(computer_use=types.ComputerUse(environment=types.Environment.ENVIRONMENT_BROWSER))],
                        )
                    )
                    
                    # Lay hanh dong (Action)
                    tool_call = next((p.function_call for p in response.candidates[0].content.parts if p.function_call), None)
                    if not tool_call:
                        await websocket.send_json({"type": "log", "message": "Hoan thanh nhiem vu!"})
                        break

                    await websocket.send_json({"type": "log", "message": f"AI dang: {tool_call.name}"})
                    
                    # Thuc thi (Click/Type) - Rut gon de demo
                    if tool_call.name == "type_text_at":
                        x, y = int((tool_call.args['x']/1000)*1280), int((tool_call.args['y']/1000)*800)
                        await page.mouse.click(x, y)
                        await page.keyboard.type(tool_call.args['text'])
                        await page.keyboard.press("Enter")
                    
                    await asyncio.sleep(2)
        except Exception as e:
            print(f"Ngat ket noi: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
