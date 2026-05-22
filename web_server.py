
from aiohttp import web
import os
import secrets
import json
import aiohttp
import urllib.parse
import random
from config import SHORTENER_URL, SHORTENER_API_KEY, WRAP_URL
from database.database import db

routes = web.RouteTableDef()

@routes.get("/", allow_head=True)
async def root_handler(request):
    return web.Response(text="ᴀɴɪᴢᴏɴᴇꜰʟɪx AUTHENTICATION GATE ᴠ12.0", content_type="text/plain")

@routes.get("/r2/{user_id}/{encrypted_hash}")
async def handle_frontend_redirect(request):
    user_id_raw = request.match_info.get('user_id')
    encrypted_hash = request.match_info.get('encrypted_hash')

    # Security: Assign and store Tab ID
    tab_id = secrets.token_urlsafe(16)
    session_data = await db.get_session_by_mask_token(encrypted_hash)
    if session_data:
        await db.update_session_security(session_data['session_id'], tab_id)

    # HTML5 Loading Page
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta name="referrer" content="no-referrer">
        <title>Verifying Session...</title>
        <style>
            body {{
                background: #0f172a;
                color: #38bdf8;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 100vh;
                margin: 0;
                overflow: hidden;
            }}
            .loader {{
                border: 4px solid rgba(56, 189, 248, 0.1);
                border-left: 4px solid #38bdf8;
                border-radius: 50%;
                width: 50px;
                height: 50px;
                animation: spin 1s linear infinite;
                margin-bottom: 20px;
            }}
            @keyframes spin {{
                0% {{ transform: rotate(0deg); }}
                100% {{ transform: rotate(360deg); }}
            }}
            .text {{
                font-size: 1.2rem;
                font-weight: 500;
                letter-spacing: 0.05em;
                animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
            }}
            @keyframes pulse {{
                0%, 100% {{ opacity: 1; }}
                50% {{ opacity: .5; }}
            }}
            .error-box {{
                display: none;
                background: #1e293b;
                padding: 20px;
                border-radius: 12px;
                border: 1px solid #ef4444;
                color: #ef4444;
                max-width: 80%;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div id="loader-container" style="display: flex; flex-direction: column; align-items: center;">
            <div class="loader"></div>
            <div class="text">SECURE VERIFICATION IN PROGRESS...</div>
        </div>
        <div id="error-container" class="error-box">
            <strong>ERROR:</strong> <span id="error-message"></span>
        </div>

        <script>
            async function startVerification() {{
                try {{
                    const response = await fetch(window.location.href + "/process");
                    const data = await response.json();

                    if (response.ok && data.redirect) {{
                        window.location.replace(data.redirect);
                    }} else {{
                        showError(data.error || "Verification Failed. Please try again.");
                    }}
                }} catch (err) {{
                    showError("Connection Error. Please check your internet.");
                }}
            }}

            function showError(msg) {{
                document.getElementById('loader-container').style.display = 'none';
                document.getElementById('error-container').style.display = 'block';
                document.getElementById('error-message').innerText = msg;
            }}

            setTimeout(startVerification, 1000);
        </script>
    </body>
    </html>
    """
    response = web.Response(text=html_content, content_type="text/html")
    response.set_cookie("tab_id", tab_id, max_age=600, httponly=True)
    return response

@routes.get("/v2/{encrypted_hash}")
async def handle_backend_verification(request):
    encrypted_hash = request.match_info.get('encrypted_hash')
    session_data = await db.get_session_by_mask_token(encrypted_hash)

    if not session_data:
        return web.Response(text="Session Expired or Invalid", status=403)

    # Security: Same-Tab Verification
    client_tab_id = request.cookies.get("tab_id")
    server_tab_id = session_data.get("tab_id")

    if not client_tab_id or client_tab_id != server_tab_id:
        # Expire session on bypass attempt
        await db.sessions.delete_one({"session_id": session_data['session_id']})

        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Security | Bypass Detected</title>
            <style>
                body { background: #020617; color: #f87171; font-family: 'Inter', system-ui, sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; padding: 20px; text-align: center; }
                .card { background: #0f172a; padding: 3rem; border-radius: 24px; border: 1px solid rgba(239, 68, 68, 0.2); box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5); max-width: 450px; width: 100%; }
                .icon { font-size: 3rem; margin-bottom: 1.5rem; }
                h1 { margin: 0 0 1rem; font-size: 1.75rem; font-weight: 800; letter-spacing: -0.025em; text-transform: uppercase; }
                p { color: #94a3b8; line-height: 1.6; font-size: 1.1rem; margin-bottom: 2rem; }
                .btn { display: block; width: 100%; padding: 1rem; background: #ef4444; color: white; text-decoration: none; border-radius: 12px; font-weight: 700; transition: all 0.2s; box-sizing: border-box; }
                .btn:hover { background: #dc2626; transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(239, 68, 68, 0.4); }
                .footer { margin-top: 1.5rem; color: #475569; font-size: 0.875rem; }
            </style>
        </head>
        <body>
            <div class="card">
                <div class="icon">🚫</div>
                <h1>Bypass Detected</h1>
                <p>Verification must be performed in the same tab where it was initiated. Link sharing or automated tools are blocked.</p>
                <a href="https://t.me/AniZoneFlix" class="btn">GET PREMIUM (BYPASS ADS)</a>
                <div class="footer">Verification session has been terminated.</div>
            </div>
        </body>
        </html>
        """
        return web.Response(text=html, content_type="text/html", status=403)

    # Mark as verified
    await db.verify_session(session_data['session_id'], session_data.get('short_token', 'v2_verified'))

    # Redirect to Bot using session_id (Standard UUID length is safe for Telegram)
    bot_username = request.app['bot'].username
    return web.HTTPFound(f"https://t.me/{bot_username}?start=verify_{session_data['session_id']}")

@routes.get("/r2/{user_id}/{encrypted_hash}/process")
async def process_frontend_redirect(request):
    try:
        # 1. Fetch credentials from DB Safely
        settings = await db.get_settings()
        shortener_api = settings.get('shortener_url', SHORTENER_URL)
        if not shortener_api.startswith(("http://", "https://")):
            shortener_api = "https://" + shortener_api

        api_key = settings.get('shortener_api', SHORTENER_API_KEY)

        user_id_raw = request.match_info.get('user_id')
        user_id = user_id_raw.strip("_") # Cleanup ________USER_ID________
        encrypted_hash = request.match_info.get('encrypted_hash')

        if not encrypted_hash:
            return web.json_response({"error": "Missing Token"}, status=400)

        # Retrieve session to ensure it exists and matches user_id
        session_data = await db.get_session_by_mask_token(encrypted_hash)
        if not session_data:
            return web.json_response({"error": "Session Expired or Invalid"}, status=403)

        if session_data['user_id'] != str(user_id):
            return web.json_response({"error": "Security Mismatch"}, status=403)

        # 2. Call shortener engine
        # We now shorten our OWN backend verification URL
        from config import WEBSITE_URL
        web_url = WEBSITE_URL.rstrip('/')
        target_to_shorten = f"{web_url}/v2/{encrypted_hash}"

        api_call_url = f"{shortener_api}/api?api={api_key}&url={urllib.parse.quote(target_to_shorten)}"

        async with aiohttp.ClientSession() as http_session:
            async with http_session.get(api_call_url, timeout=20) as response:
                resp_text = await response.text()
                if response.status != 200:
                    return web.json_response({"error": f"Shortener API Status {response.status}"}, status=500)

                try:
                    data = json.loads(resp_text)
                except:
                    # Some APIs return the shortened URL as raw text
                    if resp_text.startswith(("http://", "https://")):
                        data = {"shortened_url": resp_text.strip()}
                    else:
                        return web.json_response({"error": f"API Error Response: {resp_text[:50]}"}, status=500)

        # Helper function to find a URL in a nested dictionary or list
        def find_url(obj):
            if isinstance(obj, str) and (obj.startswith("http://") or obj.startswith("https://")):
                return obj
            elif isinstance(obj, dict):
                # prioritize common keys
                for key in ["shortened_url", "link", "url", "short_url", "short", "data", "short_link"]:
                    found = find_url(obj.get(key))
                    if found: return found
                # fallback to checking everything
                for v in obj.values():
                    found = find_url(v)
                    if found: return found
            elif isinstance(obj, list):
                for item in obj:
                    found = find_url(item)
                    if found: return found
            return None

        # Extract the short link from various possible JSON keys
        short_link = find_url(data)

        if not short_link:
            # Check for error status in JSON
            if isinstance(data, dict) and data.get("status") == "error":
                return web.json_response({"error": data.get("message", "API Error")}, status=500)
            return web.json_response({"error": f"Shortener API failed. Response: {str(data)[:100]}"}, status=500)

        # Cleanly extract short code (e.g. 'D2df' from 'https://arolinks.com/D2df')
        short_code = str(short_link).strip().rstrip('/').split('/')[-1].split('?')[0]

        if not short_code or len(short_code) < 2:
             return web.json_response({"error": "Failed to parse short code from API."}, status=500)

        # 3. Generate tracking parameter
        random_uiso = random.randint(1000, 9999)

        # 4. Combine target - Using the required WRAP_URL with underscores for code
        base_wrap_url = WRAP_URL
        absolute_redirect_target = f"{base_wrap_url}_{short_code}_&uiso={random_uiso}"

        return web.json_response({"redirect": absolute_redirect_target})

    except Exception as e:
        print(f"CRITICAL Redirection Error: {e}")
        return web.json_response({"error": str(e)}, status=500)

@routes.get("/health")
async def health(request): return web.Response(text="OK")

async def web_server(bot):
    app = web.Application()
    app['bot'] = bot
    app.add_routes(routes)
    return app
