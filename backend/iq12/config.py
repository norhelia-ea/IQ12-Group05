from pathlib import Path
import os
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
LOCAL_PROFILE = os.environ.get("IQ12_LOCAL_PROFILE", "original")
if LOCAL_PROFILE not in {"original", "validated-v2"}:
    raise ValueError("Unknown IQ12 local profile")
# The approved V2 policy is shared by local and hosted launches. Each host
# retains its own isolated V2 database; Original history is never reassigned.
LOCAL_V2 = LOCAL_PROFILE == "validated-v2"
ORIGINAL_RUNTIME = ROOT / "runtime"
RUNTIME = ORIGINAL_RUNTIME / "local-v2" if LOCAL_V2 else ORIGINAL_RUNTIME
WILLOWMERE_DIR = ROOT / "data_generation/willowmere" / ("candidates/varied_correlations_v2/outputs" if LOCAL_V2 else "outputs")
SESSION_COOKIE = "iq12_v2_local_session" if LOCAL_V2 else "iq12_session"
# Deployment reference assets are separate from mutable sessions/conversations.
RAG_DIR = Path(os.environ.get("IQ12_RAG_DIR", str(ORIGINAL_RUNTIME)))

def allowed_origins():
    origins = {"http://127.0.0.1:8000", "http://localhost:8000", "http://127.0.0.1:5173", "http://localhost:5173"}
    local_port = os.environ.get("IQ12_PORT")
    if local_port:
        if not local_port.isdecimal() or not 1 <= int(local_port) <= 65535:
            raise ValueError("IQ12_PORT must be a port number from 1 to 65535")
        origins.update({f"http://127.0.0.1:{local_port}", f"http://localhost:{local_port}"})
    for name in ("RENDER_EXTERNAL_URL", "APP_ORIGIN"):
        value = os.environ.get(name, "").rstrip("/")
        if value:
            parsed = urlsplit(value)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.path or parsed.query or parsed.fragment or parsed.username or parsed.password:
                raise ValueError(f"{name} must be a single HTTP(S) origin without a path or credentials")
            origins.add(value)
    return origins

def secure_cookies():
    return os.environ.get("RENDER") == "true" or any(
        os.environ.get(name, "").startswith("https://") for name in ("APP_ORIGIN", "RENDER_EXTERNAL_URL")
    )
QUESTIONS = [f"Q{i:02d}" for i in range(13)]
TEAMS = ["Nursing", "Emergency Services", "Clinical Operations", "Pharmacy", "Laboratory", "Diagnostic Imaging", "Administration", "Finance", "Human Resources", "Information Technology", "Facilities and Operations"]
WORDING = [
    "How satisfied are you with your company as a place to work?",
    "I know what is expected of me at work.",
    "I have the materials and equipment I need to do my work right.",
    "At work, I have the opportunity to do what I do best every day.",
    "In the last seven days, I have received recognition or praise for doing good work.",
    "My supervisor, or someone at work, seems to care about me as a person.",
    "There is someone at work who encourages my development.",
    "At work, my opinions seem to count.",
    "The mission or purpose of my company makes me feel my job is important.",
    "My associates or fellow employees are committed to doing quality work.",
    "I have a best friend at work.",
    "In the last six months, someone at work has talked to me about my progress.",
    "This last year, I have had opportunities at work to learn and grow.",
]
SHORT = ["Overall Satisfaction", "Clear Expectations", "Materials & Equipment", "Able to Be My Best", "Recognition", "Personal Support", "Urged Development", "Opinions Count", "Important Mission", "Commitment to Quality", "A Best Friend", "Progress Conversations", "Learning & Growth"]
HIERARCHY = ["Overall Satisfaction"] + ["Basic Needs"] * 2 + ["Individual Contribution"] * 4 + ["Teamwork"] * 4 + ["Growth"] * 2
