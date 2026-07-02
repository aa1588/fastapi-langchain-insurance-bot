# PNC Insurance Chatbot

A simple customer support chatbot for homeowner insurance using FastAPI, SQLite, Claude AI, and LangChain.

## Architecture Overview

```
┌─────────────────┐
│   Frontend      │  HTML/CSS/JS - Simple chat interface
│  (Browser UI)   │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐
│   Backend       │  FastAPI - Python web server
│  (main.py)      │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬─────────┐
    ▼         ▼          ▼         ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│Database│ │Chatbot │ │LangChain│ │Claude  │
│SQLite  │ │Agent   │ │Tools    │ │API     │
└────────┘ └────────┘ └────────┘ └────────┘
```

**Components:**
- **Frontend**: Simple HTML/CSS/JS chat interface
- **Backend (FastAPI)**: REST API server with endpoints
- **Database (SQLite)**: Stores homeowners, policies, and claims
- **Chatbot Agent**: LangChain agent that uses tools to query database
- **Claude AI**: Natural language understanding via Anthropic API
- **Tools**: Python functions that the agent can call (get policy, get claims, etc.)

## Project Structure

```
.
├── main.py              # FastAPI backend server
├── database.py          # SQLAlchemy models and DB setup
├── chatbot.py           # LangChain agent with tools
├── seed_data.py         # Sample data generator
├── requirements.txt     # Python dependencies
├── .env                 # API keys (not in git)
├── .env.example         # Template for .env
├── insurance.db         # SQLite database (created on first run)
├── frontend/            # Chat UI
│   ├── index.html       # Chat interface
│   ├── style.css        # Styling
│   ├── script.js        # Chat logic
│   └── README.md        # Frontend docs
└── README.md            # This file
```

## Setup Instructions

### 1. Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### 2. Backend Setup

**Step 1: Install dependencies**
```bash
pip install -r requirements.txt
```

**Step 2: Configure API key**
```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

**Step 3: Initialize database with sample data**
```bash
python seed_data.py
```

This creates 3 sample customers:
- john.smith@email.com
- sarah.j@email.com
- mbrown@email.com

**Step 4: Start the backend server**
```bash
python main.py
```

The server will start at `http://localhost:8000`

### 3. Frontend Setup

The frontend is already configured and served by FastAPI.

**Access the chat interface:**
- Open your browser and go to: `http://localhost:8000`
- Click "Start Chat"
- Provide your email when prompted
- Start chatting!

## Usage

### Using the Chat Interface

1. Navigate to `http://localhost:8000`
2. Click "Start Chat"
3. Enter a test email (e.g., `john.smith@email.com`)
4. Ask questions about your policy:
   - "What's my policy number?"
   - "How much coverage do I have?"
   - "Show me my claims"
   - "When does my policy expire?"
   - "What's my premium?"

### Using the API Directly

**Chat endpoint:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is my coverage?",
    "customer_email": "john.smith@email.com"
  }'
```

**Get policy:**
```bash
curl http://localhost:8000/my-policy/john.smith@email.com
```

**Get claims:**
```bash
curl http://localhost:8000/my-claims/john.smith@email.com
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Chat interface (HTML) |
| POST | `/chat` | Send message to chatbot |
| GET | `/my-policy/{email}` | Get customer's policy |
| GET | `/my-claims/{email}` | Get customer's claims |

## Database Schema

**homeowners**
- id, name, email, phone, address, created_at

**policies**
- id, homeowner_id, policy_number, coverage_amount, premium, start_date, end_date, status

**claims**
- id, policy_id, claim_number, claim_type, amount, description, status, filed_date

## Chatbot Capabilities

The AI agent can:
- ✅ Look up policy information
- ✅ Check coverage amounts
- ✅ View claim status
- ✅ Get claim details by claim number
- ✅ Answer general insurance questions
- ❌ Only responds to P&C insurance questions
- ❌ Cannot access other customers' data

## Tech Stack

- **Backend**: FastAPI 0.115.0
- **Database**: SQLite with SQLAlchemy 2.0.36
- **AI Framework**: LangChain 0.3.7
- **LLM**: Claude (Anthropic) via langchain-anthropic 0.3.0
- **Frontend**: Vanilla HTML/CSS/JavaScript

## Troubleshooting

**Issue: "Customer not found"**
- Use one of the test emails: john.smith@email.com, sarah.j@email.com, or mbrown@email.com

**Issue: "API key not configured"**
- Check your `.env` file has `ANTHROPIC_API_KEY=your-key`
- Restart the server after updating `.env`

**Issue: "Model not found" (404)**
- Your API key may not have access to the model
- The code uses `claude-haiku-4-5-20251001`
- Check available models in your Anthropic console

**Issue: Server won't start**
- Check if port 8000 is already in use
- Try a different port: `uvicorn main:app --port 8001`

## Development Notes

This is a teaching project designed for simplicity:
- No authentication/authorization (use test emails)
- Single SQLite database (not for production)
- Simple error handling
- No session management
- Frontend and backend served together

For production, you would add:
- Proper authentication (OAuth, JWT)
- PostgreSQL or similar database
- Rate limiting
- Session management
- Separate frontend deployment
- Comprehensive error handling
- Logging and monitoring
