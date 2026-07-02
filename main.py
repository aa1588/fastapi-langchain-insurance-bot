from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db, init_db, Homeowner, Policy, Claim
from chatbot import chat
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(title="PNC Insurance Chatbot API")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Pydantic models for requests
class ChatRequest(BaseModel):
    message: str
    customer_email: str

class ChatResponse(BaseModel):
    response: str

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()
    print("Database initialized!")

# Routes
@app.get("/")
def read_root():
    return FileResponse("frontend/index.html")

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """Main chat endpoint - customer must provide their email"""
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(status_code=500, detail="ANTHROPIC_API_KEY not configured")
    
    # Verify customer exists
    homeowner = db.query(Homeowner).filter(Homeowner.email == request.customer_email).first()
    if not homeowner:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    response = chat(request.message, request.customer_email, db)
    return ChatResponse(response=response)

@app.get("/my-policy/{email}")
def get_my_policy(email: str, db: Session = Depends(get_db)):
    """Get customer's policy"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="No policy found")
    
    return policy

@app.get("/my-claims/{email}")
def get_my_claims(email: str, db: Session = Depends(get_db)):
    """Get customer's claims"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        return []
    
    claims = db.query(Claim).filter(Claim.policy_id == policy.id).all()
    return claims

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
