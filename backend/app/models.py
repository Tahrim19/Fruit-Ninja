from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ChallengeCreate(BaseModel):
    ## what frontend sends when creating a challenge
    player_name:str = "Player A" # default if not provided
    
class ChallengeResponse(BaseModel):
    ## what backend sends back when challenger is created
    session_id:str
    share_link:str
    qr_code_url:str
    created_at:datetime
    status:str #waiting, active, completed
    
class ScoreSubmit(BaseModel):
    ## whar frontend sends when game ends
    session_id:str
    player_name:str 
    score:int
    fruits_slashed:int
    bombs_hit:int

