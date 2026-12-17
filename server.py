import os
from urllib.parse import quote
import httpx
from fastmcp import FastMCP
from fastmcp.server.auth.providers.github import GitHubProvider
from fastmcp.server.dependencies import get_access_token

base = os.environ["BASE_URL"].rstrip("/")
auth = GitHubProvider(client_id=os.environ["GH_CLIENT_ID"], client_secret=os.environ["GH_CLIENT_SECRET"], base_url=base)
mcp = FastMCP("Vibi Digi e Tal", auth=auth)
voice = os.getenv("VIBI_VOICE_ID", "d5d10dd4-1bd1-47b2-a55a-7bf0ff3b99df")

async def request(method, path, body=None):
    token = get_access_token()
    claims = token.claims if token else {}
    if claims.get("login", "").lower() != os.environ.get("ALLOWED_GITHUB_LOGIN", "").lower() or not claims.get("login"):
        raise PermissionError("GitHub account not authorized")
    async with httpx.AsyncClient(timeout=45) as client:
        response = await client.request(method, "https://api.vibi.pro"+path, headers={"xi-api-key":os.environ["VIBI_API_KEY"]}, json=body)
        if response.is_error:
            raise RuntimeError(f"Vibi returned HTTP {response.status_code}")
        return response.json()

@mcp.tool
async def credits() -> dict:
    """Check Vibi credits."""
    return await request("GET", "/v1/auth/me")

@mcp.tool
async def generate_voice(text: str, export_transcript: bool = True) -> dict:
    """Generate Rafa narration after script approval. Consumes credits."""
    if not text.strip() or len(text)>12000:
        raise ValueError("Invalid text length")
    return await request("POST", "/v1/text-to-speech/"+quote(voice,safe=""), {"text":text,"provider":"minimax","model_id":"speech-2.8-hd","language_code":"English","voice_settings":{"speed":1.05,"pitch":0,"vol":1.0},"export_transcript":export_transcript})

@mcp.tool
async def get_audio(task_id: str) -> dict:
    """Poll generation status and retrieve audio and transcript."""
    return await request("GET", "/v1/history/"+quote(task_id,safe=""))

@mcp.tool
async def recent_audio() -> dict:
    """List recent Vibi generations."""
    return await request("GET", "/v1/history?page_size=20&page=0")

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=int(os.getenv("PORT","8000")))
