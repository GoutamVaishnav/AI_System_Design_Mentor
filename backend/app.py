import os
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

load_dotenv()

app = FastAPI(title="AI System Design Mentor")

DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3001",
    "https://ai-system-design-mentor-tau.vercel.app",
]


def get_allowed_origins():
    configured_origins = os.getenv("ALLOWED_ORIGINS") or os.getenv("FRONTEND_URL", "")
    extra_origins = [
        origin.strip().rstrip("/")
        for origin in configured_origins.split(",")
        if origin.strip()
    ]
    return [*DEFAULT_ALLOWED_ORIGINS, *extra_origins]


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def has_real_env_value(name: str):
    value = os.getenv(name, "").strip()
    return bool(value and not value.startswith("your_"))


class GenerateRequest(BaseModel):
    system_name: str
    expected_users: str = "10 million"
    priority: str = "scalability"


SYSTEM_BLUEPRINTS = {
    "whatsapp": {
        "features": ["One-to-one chat", "Group chat", "Media sharing", "Read receipts", "Push notifications"],
        "components": ["Chat API", "WebSocket gateway", "Message queue", "Presence service", "Media service"],
        "database": "Cassandra or DynamoDB for messages, PostgreSQL for users and groups",
        "schema": ["users(id, phone, name)", "conversations(id, type)", "messages(id, conversation_id, sender_id, body, sent_at)", "presence(user_id, status)"],
        "cache": "Redis for online presence, sessions, and recent conversations",
        "diagram": "flowchart LR\nClient-->WS[WebSocket Gateway]\nWS-->Chat[Chat Service]\nChat-->Queue[Message Queue]\nQueue-->Delivery[Delivery Worker]\nDelivery-->MsgDB[(Message DB)]\nChat-->Presence[(Redis Presence)]\nClient-->Media[Media Service]\nMedia-->ObjectStore[(Object Storage)]",
    },
    "netflix": {
        "features": ["Video catalog", "Video streaming", "Recommendations", "Watch history", "Subscriptions"],
        "components": ["Catalog service", "Playback service", "Recommendation service", "CDN", "Transcoding workers"],
        "database": "PostgreSQL for catalog metadata, object storage for videos, analytics store for events",
        "schema": ["users(id, email, plan)", "videos(id, title, genre, asset_url)", "watch_history(user_id, video_id, progress)", "ratings(user_id, video_id, score)"],
        "cache": "CDN for video chunks, Redis for hot catalog and user sessions",
        "diagram": "flowchart LR\nClient-->API[API Gateway]\nAPI-->Catalog[Catalog Service]\nAPI-->Playback[Playback Service]\nPlayback-->CDN[CDN]\nCDN-->Client\nCatalog-->DB[(Catalog DB)]\nClient-->Events[Watch Events]\nEvents-->Reco[Recommendation Service]",
    },
    "instagram": {
        "features": ["Photo/video posts", "Feed", "Likes and comments", "Follow graph", "Stories"],
        "components": ["Post service", "Feed service", "Media service", "Social graph service", "Notification service"],
        "database": "PostgreSQL for users, graph store for follows, object storage for media",
        "schema": ["users(id, username)", "posts(id, user_id, caption, media_url)", "follows(follower_id, followee_id)", "comments(id, post_id, user_id, body)", "likes(user_id, post_id)"],
        "cache": "Redis for feed cache, session data, and hot posts",
        "diagram": "flowchart LR\nClient-->API[API Gateway]\nAPI-->Post[Post Service]\nPost-->Media[Media Service]\nMedia-->ObjectStore[(Object Storage)]\nAPI-->Feed[Feed Service]\nFeed-->Cache[(Feed Cache)]\nFeed-->Graph[Social Graph]\nPost-->Notify[Notification Service]",
    },
    "youtube": {
        "features": ["Video upload", "Video streaming", "Search", "Comments", "Recommendations"],
        "components": ["Upload service", "Transcoding workers", "Playback service", "Search service", "Recommendation service"],
        "database": "PostgreSQL for metadata, object storage for videos, search index for discovery",
        "schema": ["users(id, channel_name)", "videos(id, owner_id, title, status, asset_url)", "comments(id, video_id, user_id, body)", "views(video_id, user_id, watched_at)"],
        "cache": "CDN for video delivery, Redis for hot metadata and counters",
        "diagram": "flowchart LR\nCreator-->Upload[Upload Service]\nUpload-->Queue[Transcode Queue]\nQueue-->Transcoder[Transcoding Workers]\nTranscoder-->Storage[(Video Storage)]\nViewer-->Playback[Playback Service]\nPlayback-->CDN[CDN]\nViewer-->Search[Search Service]\nSearch-->Index[(Search Index)]",
    },
    "uber": {
        "features": ["Ride booking", "Driver matching", "Live location tracking", "Fare estimation", "Payments"],
        "components": ["Ride service", "Matching service", "Location service", "Pricing service", "Payment service"],
        "database": "PostgreSQL for rides/payments, geospatial index for nearby drivers, event stream for locations",
        "schema": ["users(id, role, phone)", "rides(id, rider_id, driver_id, status, fare)", "driver_locations(driver_id, lat, lng, updated_at)", "payments(id, ride_id, amount, status)"],
        "cache": "Redis GEO for nearby drivers and active ride state",
        "diagram": "flowchart LR\nRider-->API[API Gateway]\nDriver-->Location[Location Service]\nLocation-->Geo[(Redis GEO)]\nAPI-->Ride[Ride Service]\nRide-->Match[Matching Service]\nMatch-->Geo\nRide-->Pricing[Pricing Service]\nRide-->Payment[Payment Service]\nRide-->DB[(Ride DB)]",
    },
}


def pick_blueprint(system_name: str):
    name = system_name.strip().lower()
    for key, blueprint in SYSTEM_BLUEPRINTS.items():
        if key in name:
            return key.title(), blueprint
    return system_name.strip() or "Custom System", {
        "features": ["User management", "Core business workflow", "Search", "Notifications", "Admin monitoring"],
        "components": ["API gateway", "Application service", "Worker service", "Cache", "Database"],
        "database": "PostgreSQL for core data, object storage for files, Redis for cache",
        "schema": ["users(id, name, email)", "items(id, owner_id, title, status)", "events(id, item_id, type, created_at)", "notifications(id, user_id, message)"],
        "cache": "Redis for sessions, hot reads, and rate limits",
        "diagram": "flowchart LR\nClient-->Gateway[API Gateway]\nGateway-->Service[App Service]\nService-->DB[(Database)]\nService-->Cache[(Redis Cache)]\nService-->Queue[Message Queue]\nQueue-->Worker[Worker Service]",
    }


def demo_design_response(query: str, system_name: str, expected_users: str, priority: str, reason: str):
    title, blueprint = pick_blueprint(system_name)
    note = (
        "Demo fallback used because the live LLM API could not complete the request. "
        f"Reason: {reason}"
    )
    return {
        "requirements": (
            f"{note}\n\n"
            "Functional Requirements:\n"
            + "\n".join(f"- {feature}" for feature in blueprint["features"])
            + "\n\n"
            "Non Functional Requirements:\n"
            f"- Support around {expected_users}\n"
            f"- Optimize for {priority}\n"
            "- High availability for critical APIs\n"
            "- Horizontal scalability for traffic spikes\n"
            "- Durable storage and secure access control"
        ),
        "architecture": (
            "High Level Architecture:\n"
            f"{title} needs a focused architecture around {', '.join(blueprint['components']).lower()}.\n\n"
            "Components:\n"
            + "\n".join(f"- {component}" for component in blueprint["components"])
            + "\n\n"
            "Service Flow:\n"
            "- Client sends request to API gateway\n"
            "- Gateway routes request to the correct domain service\n"
            "- Service reads/writes database and cache\n"
            "- Async work is pushed to queues/workers when needed\n"
            "- Response is returned to the client with low latency\n\n"
            "Mermaid Diagram:\n```mermaid\n"
            f"{blueprint['diagram']}\n"
            "```"
        ),
        "database": (
            "Database Choice:\n"
            f"{blueprint['database']}.\n\n"
            "Basic Schema:\n"
            + "\n".join(f"- {table}" for table in blueprint["schema"])
        ),
        "scaling": (
            f"Caching:\n- {blueprint['cache']}\n- CDN for media/static content where applicable\n\n"
            "Load Balancing:\n- Load balancer in front of stateless API servers\n\n"
            "Scaling Strategies:\n- Horizontal scaling\n- Database indexes and partitioning\n"
            "- Queue-based async processing\n- Read replicas for read-heavy traffic"
        ),
        "final_report": (
            f"# {title} System Design Report\n\nQuery: {query}\n\n{note}\n\n"
            f"This design focuses on {priority} for roughly {expected_users}. "
            "This fallback report keeps the app usable for demos while your LLM API limit "
            "quota resets. When quota is available, the five-agent LangGraph workflow will "
            "produce the live AI-generated report."
        ),
        "sources": [],
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "has_google_key": has_real_env_value("GOOGLE_API_KEY"),
        "has_groq_key": has_real_env_value("GROQ_API_KEY"),
        "groq_model": os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
    }


@app.post("/upload")
async def upload(files: List[UploadFile] = File(...)):
    from rag.ingest import ingest_pdfs

    try:
        indexed = await ingest_pdfs(files)
        return {"message": "Documents indexed", "chunks": indexed}
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={
                "error": "Upload failed",
                "detail": str(exc)[:500],
            },
        )


@app.post("/generate")
def generate(request: GenerateRequest):
    query = (
        f"Design {request.system_name}. Expected users: {request.expected_users}. "
        f"Priority: {request.priority}."
    )
    try:
        from graph.workflow import build_graph
        from rag.retriever import get_sources

        graph = build_graph()
        result = graph.invoke({"query": query})
        sources = get_sources(query)
    except Exception as exc:
        message = str(exc)
        if "429" in message or "quota" in message.lower() or "ResourceExhausted" in message:
            return demo_design_response(
                query,
                request.system_name,
                request.expected_users,
                request.priority,
                "LLM API quota exceeded",
            )
        if "GROQ_API_KEY" in message or "api_key" in message:
            return demo_design_response(
                query,
                request.system_name,
                request.expected_users,
                request.priority,
                "Groq API key is missing",
            )
        return demo_design_response(
            query,
            request.system_name,
            request.expected_users,
            request.priority,
            f"Live agent generation failed: {message[:160]}",
        )

    return {
        "requirements": result.get("requirements", ""),
        "architecture": result.get("architecture", ""),
        "database": result.get("database", ""),
        "scaling": result.get("scaling", ""),
        "final_report": result.get("final_report", ""),
        "sources": sources,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
