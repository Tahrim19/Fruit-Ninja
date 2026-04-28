import uuid
import qrcode
from io import BytesIO
import base64
from datetime import datetime
import json
from fakeredis import FakeAsyncRedis

## create redis client
redis_client = FakeAsyncRedis(decode_responses=True)

# redis key prefixes
CHALLENGE_PREFIX = "challenge:"
TTL_SECONDS = 3600 # 1 hour expiry

## create a new challenge session
async def create_challenge(player_name:str) -> dict:
    #generate random id 
    session_id = uuid.uuid4().hex[:6].upper()
    #create share link
    share_link = f"http:localhost:5173/play/{session_id}"
    #generate qr code
    qr = qrcode.QRCode(version=1, box_size=10,border=2)
    qr.add_data(share_link)
    qr.make(fit=True)
    #convert qr to image
    img = qr.make_image(fill_color="black", back_color="white")
    #convert image to base64 (o frontend can display it)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
    # Store in "database"
    challenge = {
        "session_id": session_id,
        "creator_name": player_name,
        "creator_score": None,
        "challenger_name": None,
        "challenger_score": None,
        "share_link": share_link,
        "qr_code_base64": f"data:image/png;base64,{qr_base64}",
        "created_at": datetime.now().isoformat(),
        "status": "waiting"
    }
    await redis_client.setex(
        f"{CHALLENGE_PREFIX}:{session_id}",
        TTL_SECONDS,
        json.dumps(challenge)
    )
    return challenge

## get challenge from redis
async def get_challenge(session_id: str) -> dict:
    data = await redis_client.get(f"{CHALLENGE_PREFIX}:{session_id}")
    if data:
        return json.loads(data)
    else:
        return None

##Submit score for a challenge
async def submit_score(session_id: str, player_name: str, score: int,
                      fruits_slashed: int, bombs_hit: int) -> dict:
    """Submit score to Redis"""
    
    key = f"{CHALLENGE_PREFIX}{session_id}"
    data = await redis_client.get(key)
    
    if not data:
        return {"error": "Challenge not found"}
    
    challenge = json.loads(data)
    
    # Update score logic (same as before)
    if challenge["creator_score"] is None:
        challenge["creator_score"] = score
        challenge["creator_name"] = player_name
        challenge["creator_stats"] = {
            "fruits_slashed": fruits_slashed,
            "bombs_hit": bombs_hit
        }
        challenge["status"] = "active"
        message = "Score submitted! Waiting for challenger."
    
    elif challenge["challenger_score"] is None:
        challenge["challenger_score"] = score
        challenge["challenger_name"] = player_name
        challenge["challenger_stats"] = {
            "fruits_slashed": fruits_slashed,
            "bombs_hit": bombs_hit
        }
        challenge["status"] = "completed"
        
        # Determine winner
        c_score = challenge["creator_score"]
        ch_score = challenge["challenger_score"]
        
        if c_score > ch_score:
            challenge["winner"] = challenge["creator_name"]
        elif ch_score > c_score:
            challenge["winner"] = challenge["challenger_name"]
        else:
            challenge["winner"] = "Tie"
        
        message = "Challenge complete!"
    else:
        return {"error": "Challenge already complete"}
    
    # Save back to Redis
    await redis_client.setex(key, TTL_SECONDS, json.dumps(challenge))
    
    return {
        "message": message,
        "status": challenge["status"],
        "winner": challenge.get("winner")
    }
    

## Get final results
async def get_result(session_id: str) -> dict:
    challenge = await get_challenge(session_id)
    if not challenge:
        return {"error": "Challenge not found"}
    
    if challenge["status"] != "completed":
        return {"status": challenge["status"], "message": "Challenge still active"}
    
    return {
        "creator": {
            "name": challenge["creator_name"],
            "score": challenge["creator_score"]
        },
        "challenger": {
            "name": challenge["challenger_name"],
            "score": challenge["challenger_score"]
        },
        "winner": challenge.get("winner"),
        "status": "completed"
    }
    