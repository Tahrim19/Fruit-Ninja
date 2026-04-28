from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models import ChallengeCreate, ScoreSubmit
from app.services.challenge import create_challenge, get_challenge, submit_score, get_result

app = FastAPI(title="Fruit Ninja API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Fruit Ninja API is running!"}

# ========== CHALLENGE API ==========

@app.post("/api/challenge/create")
## Player A creates a challenge
async def create_new_challenge(data: ChallengeCreate):
    challenge = await create_challenge(data.player_name)
    return {
        "session_id": challenge["session_id"],
        "share_link": challenge["share_link"],
        "qr_code": challenge["qr_code_base64"],
        "status": challenge["status"]
    }

@app.get("/api/challenge/{session_id}")
##Player B checks if challenge exists
async def join_challenge(session_id: str):
    challenge = await get_challenge(session_id)
    if not challenge:
        return {"error": "Challenge not found"}
    
    return {
        "session_id": challenge["session_id"],
        "creator_name": challenge["creator_name"],
        "status": challenge["status"],
        "share_link": challenge["share_link"]
    }

@app.post("/api/challenge/{session_id}/score")
## Submit score after playing
async def submit_challenge_score(session_id: str, data: ScoreSubmit):
    result = await submit_score(
        session_id=session_id,
        player_name=data.player_name,
        score=data.score,
        fruits_slashed=data.fruits_slashed,
        bombs_hit=data.bombs_hit
    )
    return result

@app.get("/api/challenge/{session_id}/result")
## Get final results
async def get_challenge_result(session_id: str):
    return await get_result(session_id)