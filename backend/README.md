# A.R.I.D.A Backend

FastAPI backend for A.R.I.D.A AI assistant.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python run.py
```

The server starts at `http://localhost:8000`.

## API Endpoints

- `POST /api/chat` - Send messages to A.R.I.D.A
- `GET /api/health` - Health check
- `GET /api/conversations` - List conversations
- `POST /api/conversations` - Create new conversation
- `GET /api/conversations/{id}` - Get conversation details
- `DELETE /api/conversations/{id}` - Delete conversation
- `POST /api/transcribe` - Transcribe audio files
- `GET /api/commands` - List available commands
- `DELETE /api/memory` - Clear memory

## Configuration

Create a `.env` file with your Groq API key:

```
GROQ_API_KEY=your_key_here
```

Get a free key at https://console.groq.com
