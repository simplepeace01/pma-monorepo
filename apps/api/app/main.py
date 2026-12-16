"""PMA generation API; migrated from the legacy local implementation."""
import hmac, json, os, re, sqlite3, time, uuid
from urllib.parse import urlsplit
from datetime import datetime, timezone
from pathlib import Path
import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(os.getenv("DATABASE_PATH", "./data/pma.sqlite3"))
TIMEOUT = float(os.getenv("GENERATION_TIMEOUT_SECONDS", "45"))
app = FastAPI(title="PMA Content API", version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_origin_regex=r"^chrome-extension://[a-p]{32}$",
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
    allow_credentials=False,
)
cooldowns: dict[str, float] = {}
key_cursor: dict[str, int] = {}

class BrowserInspection(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    title: str = Field(default="", max_length=300)
    webmcp_available: bool = False
    tools: list[dict] = Field(default_factory=list, max_length=20)
    editable_fields: list[dict] = Field(default_factory=list, max_length=20)
    discovery_error: str | None = Field(default=None, max_length=240)


def _require_browser_bridge(authorization: str | None) -> None:
    expected = os.getenv("PMA_BROWSER_BRIDGE_TOKEN", "").strip()
    if len(expected) < 32:
        raise HTTPException(503, "Browser bridge is disabled. Configure PMA_BROWSER_BRIDGE_TOKEN.")
    supplied = authorization[7:].strip() if authorization and authorization.startswith("Bearer ") else ""
    if not supplied or not hmac.compare_digest(supplied, expected):
        raise HTTPException(401, "Invalid browser bridge token.")


class GenerateRequest(BaseModel):
    idea: str = Field(min_length=8, max_length=6000)
    source: str = Field(default="telegram", max_length=40)
    user_id: str = Field(default="", max_length=80)

def keys(name: str) -> list[str]:
    return [v.strip() for v in os.getenv(name, "").split(",") if v.strip()]

def configs() -> list[dict]:
    providers = {
        "gemini": {"keys": keys("GEMINI_API_KEYS") or keys("GEMINI_API_KEY"), "model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), "kind": "gemini"},
        "groq": {"keys": keys("GROQ_API_KEYS") or keys("GROQ_API_KEY"), "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), "base": os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"), "kind": "openai"},
        "openrouter": {"keys": keys("OPENROUTER_API_KEYS") or keys("OPENROUTER_API_KEY"), "model": os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free"), "base": os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"), "kind": "openai"},
        "openai": {"keys": keys("OPENAI_API_KEYS") or keys("OPENAI_API_KEY"), "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), "base": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"), "kind": "openai"},
        "perplexity": {"keys": keys("PERPLEXITY_API_KEYS") or keys("PERPLEXITY_API_KEY"), "model": os.getenv("PERPLEXITY_MODEL", "sonar"), "base": os.getenv("PERPLEXITY_BASE_URL", "https://api.perplexity.ai"), "kind": "openai"},
    }
    order = [x.strip().lower() for x in os.getenv("AI_PROVIDER_ORDER", "gemini,groq,openrouter,openai,perplexity").split(",") if x.strip()]
    return [{"name": name, **providers[name]} for name in order if name in providers and providers[name]["keys"]]

def db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS ideas (id TEXT PRIMARY KEY, raw_input TEXT NOT NULL, source TEXT NOT NULL, user_id TEXT, created_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS content_assets (id TEXT PRIMARY KEY, idea_id TEXT NOT NULL, platform TEXT NOT NULL, content_json TEXT NOT NULL, provider TEXT, model TEXT, created_at TEXT NOT NULL)""")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"ok": True, "version": app.version, "configured_providers": [p["name"] for p in configs()]}

@app.get("/browser/bridge/health")
def browser_bridge_health(authorization: str | None = Header(default=None)):
    _require_browser_bridge(authorization)
    return {"ok": True, "bridge": "ready"}


@app.post("/browser/bridge/inspect")
def browser_bridge_inspect(request: BrowserInspection, authorization: str | None = Header(default=None)):
    _require_browser_bridge(authorization)
    parsed = urlsplit(request.url)
    local_http = parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"}
    if parsed.scheme != "https" and not local_http:
        raise HTTPException(422, "Only HTTPS pages or loopback HTTP pages can be inspected.")
    if parsed.username or parsed.password:
        raise HTTPException(422, "Page URLs must not contain embedded credentials.")
    metadata_size = len(json.dumps(
        {"tools": request.tools, "editable_fields": request.editable_fields},
        ensure_ascii=False, default=str
    ))
    if metadata_size > 16000:
        raise HTTPException(413, "Browser inspection metadata exceeds the size limit.")
    return {
        "ok": True,
        "accepted": True,
        "webmcp_available": request.webmcp_available,
        "tool_count": len(request.tools),
        "editable_field_count": len(request.editable_fields),
    }


def prompt_for(idea: str) -> str:
    return f"""You are PMA, a personal media content strategist.
Transform the user's original thought into engaging, intellectually honest social content. Preserve its meaning. Never invent facts, credentials, product capabilities, research findings, or personal experiences. Avoid generic hype, fake controversy, engagement bait, and repetitive AI clichés.
Voice: curious, systems-oriented, thoughtful, clear, confident but not arrogant. Balance intellectual exploration and product visibility.
Return ONLY valid JSON with exactly these keys:
{{"topic":"short label","content_angle":"one sentence","x_posts":["post 1","post 2","post 3"],"facebook_post":"complete post","tiktok_script":{{"hook":"opening","beats":["beat 1","beat 2","beat 3"],"closing":"closing","caption":"caption"}},"hooks":["hook 1","hook 2","hook 3"],"discussion_questions":["question 1","question 2"],"caveats":[]}}
X posts must be distinct and standalone. Facebook should invite substantive discussion. TikTok should be a practical short talking-head script. Do not claim anything was published.
Original idea:
<idea>{idea}</idea>"""

def parse_json(raw: str) -> dict:
    cleaned = re.sub(r"^\`\`\`(?:json)?\s*", "", raw.strip(), flags=re.I)
    cleaned = re.sub(r"\s*\`\`\`$", "", cleaned)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.S)
        if not match: raise ValueError("No JSON object returned")
        data = json.loads(match.group())
    required = ["topic","content_angle","x_posts","facebook_post","tiktok_script","hooks","discussion_questions","caveats"]
    if not isinstance(data, dict) or any(k not in data for k in required) or not isinstance(data["x_posts"], list) or not data["x_posts"]:
        raise ValueError("Invalid content schema")
    return data

async def call(provider: dict, key: str, prompt: str) -> str:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        if provider["kind"] == "gemini":
            url = "https://generativelanguage.googleapis.com/v1beta/models/" + provider["model"] + ":generateContent"
            response = await client.post(url, params={"key": key}, json={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.8,"responseMimeType":"application/json"}})
            response.raise_for_status()
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]
        headers = {"Authorization": f"Bearer {key}", "Content-Type":"application/json"}
        if provider["name"] == "openrouter":
            headers.update({"HTTP-Referer":os.getenv("OPENROUTER_SITE_URL","http://localhost"),"X-Title":"PMA Personal Media Agent"})
        payload = {"model":provider["model"],"messages":[{"role":"user","content":prompt}]}
        if provider["name"] != "perplexity": payload["response_format"] = {"type":"json_object"}
        if not provider["model"].lower().startswith("gpt-5"): payload["temperature"] = 0.8
        response = await client.post(provider["base"].rstrip("/")+"/chat/completions",headers=headers,json=payload)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

def safe_error_detail(response: httpx.Response) -> str:
    body = response.text[:1000]
    for env_name in ("GEMINI_API_KEYS","GEMINI_API_KEY","GROQ_API_KEYS","GROQ_API_KEY","OPENROUTER_API_KEYS","OPENROUTER_API_KEY","OPENAI_API_KEYS","OPENAI_API_KEY","PERPLEXITY_API_KEYS","PERPLEXITY_API_KEY"):
        for secret in keys(env_name):
            body = body.replace(secret, "[REDACTED]") if secret else body
    return body

async def route(idea: str):
    providers = configs()
    if not providers: raise HTTPException(503,"No AI providers configured. Add API keys to .env.")
    errors = []
    for provider in providers:
        name = provider["name"]
        if cooldowns.get(name, 0) > time.time():
            errors.append(f"{name}: provider cooling down"); continue
        pkeys = provider["keys"]; start = key_cursor.get(name,0) % len(pkeys)
        for offset,key in enumerate(pkeys[start:]+pkeys[:start]):
            try:
                content = parse_json(await call(provider,key,prompt_for(idea)))
                key_cursor[name] = (start+offset+1) % len(pkeys); cooldowns.pop(name,None)
                return content,name,provider["model"]
            except httpx.HTTPStatusError as exc:
                code=exc.response.status_code
                errors.append(f"{name} | model={provider['model']} | HTTP={code} | URL={str(exc.request.url).split('?')[0]} | response={safe_error_detail(exc.response)}")
                if code in (401,403): continue
                if code == 429: cooldowns[name]=time.time()+float(os.getenv("AI_RATE_LIMIT_COOLDOWN","90"))
                elif code >= 500: cooldowns[name]=time.time()+float(os.getenv("AI_ERROR_COOLDOWN","30"))
                break
            except httpx.RequestError as exc:
                errors.append(f"{name}: network/timeout ({type(exc).__name__})"); cooldowns[name]=time.time()+float(os.getenv("AI_ERROR_COOLDOWN","30")); break
            except (KeyError,IndexError,ValueError) as exc:
                errors.append(f"{name}: invalid response ({type(exc).__name__}: {exc})"); cooldowns[name]=time.time()+15; break
    raise HTTPException(502,"All configured providers failed or are cooling down.\n"+"\n".join(errors))

@app.post("/generate")
async def generate(request: GenerateRequest):
    idea=request.idea.strip()
    content,provider,model=await route(idea)
    idea_id=str(uuid.uuid4()); created_at=datetime.now(timezone.utc).isoformat()
    with db() as conn:
        conn.execute("INSERT INTO ideas VALUES(?,?,?,?,?)",(idea_id,idea,request.source,request.user_id,created_at))
        conn.execute("INSERT INTO content_assets VALUES(?,?,?,?,?,?,?)",(str(uuid.uuid4()),idea_id,"bundle",json.dumps(content,ensure_ascii=False),provider,model,created_at))
    return {"ok":True,"idea_id":idea_id,"created_at":created_at,"provider":provider,"model":model,"content":content}
