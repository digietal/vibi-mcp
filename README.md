# Vibi MCP

Deploy on Railway. Set BASE_URL (public HTTPS origin), GH_CLIENT_ID, GH_CLIENT_SECRET, ALLOWED_GITHUB_LOGIN (your GitHub login), VIBI_API_KEY in Variables. GitHub OAuth callback: BASE_URL/auth/callback. Connect ChatGPT to BASE_URL/mcp using OAuth. Never commit credentials. All Vibi calls deny access unless authenticated login matches allowlist. Test OAuth and credits before generating. API and deployment not yet live-tested.
