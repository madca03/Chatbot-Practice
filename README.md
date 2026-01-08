# Streaming AI Chat Application

A modern, real-time AI chat application built with FastAPI, React, and Agno, featuring Server-Sent Events (SSE) for streaming responses with both async and sync modes.

## 🚀 Features

- **Real-time Streaming**: Server-Sent Events (SSE) for instant AI response streaming
- **Dual Mode Operation**: Compare async (`agent.arun`) vs sync (`agent.run`) streaming
- **Markdown Rendering**: Full markdown support for both reasoning and final answers
- **Separated Reasoning**: View AI thinking process independently from final responses
- **Responsive Design**: Modern, clean UI with gradient styling
- **OpenRouter Integration**: Support for multiple LLM providers via OpenRouter

## 📋 Prerequisites

Before running this project, ensure you have installed:

- **Python 3.9+** - [Download here](https://www.python.org/downloads/)
- **Node.js 18+** - [Download here](https://nodejs.org/)
- **npm** (comes with Node.js)
- **Git** - [Download here](https://git-scm.com/)

## 🔧 Environment Setup

### ⚠️ Important: Environment Variables Required

**YES**, you need to set up your own environment variables on another machine. The project requires an OpenRouter API key to function.

### 1. Getting Your OpenRouter API Key

1. Visit [OpenRouter.ai](https://openrouter.ai/)
2. Sign up for an account
3. Navigate to API Keys section
4. Create a new API key
5. Copy your API key (format: `sk-or-v1-...`)

### 2. Available LLM Models

Choose a model from OpenRouter's marketplace. Popular free/paid options:
- `z-ai/glm-4.7` (Free tier available)
- `google/gemma-7b-it:free`
- `mistralai/mistral-7b-instruct:free`
- `openai/gpt-4` (Paid)
- `anthropic/claude-3-haiku` (Paid)

Check [OpenRouter Models](https://openrouter.ai/models) for more options.

## 🛠️ Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd sample_app
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

### 3. Configure Environment Variables

Edit the `backend/.env` file and add your configuration:

```env
# ===== REQUIRED =====
# Get your API key from https://openrouter.ai/
OPENROUTER_API_KEY=sk-or-v1-your-api-key-here

# Choose your model (examples: z-ai/glm-4.7, google/gemma-7b-it:free)
OPENROUTER_MODEL=z-ai/glm-4.7

# ===== OPTIONAL =====
# Agno Configuration
AGNO_PROVIDER=openrouter
AGNO_INSTRUCTIONS=Always respond in English only. Do not use any other languages.

# CORS Configuration (comma-separated)
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Logging
LOG_LEVEL=INFO

# Server
HOST=0.0.0.0
PORT=8000

# Debug Mode (true/false)
DEBUG_MODE=true
```

### 4. Frontend Setup

Open a new terminal:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install --legacy-peer-deps

# or if that doesn't work
npm install --legacy-peer-deps --force
```

## 🚀 Running the Application

### 1. Start Backend Server

In your backend terminal (with virtual environment activated):

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Backend will run at:** `http://localhost:8000`

**API Documentation:** `http://localhost:8000/docs`

### 2. Start Frontend Development Server

In your frontend terminal:

```bash
cd frontend
npm run dev
```

**Frontend will run at:** `http://localhost:5173`

### 3. Access the Application

Open your browser and navigate to:

- **Main Chat (Async)**: `http://localhost:5173/`
- **Sync Chat**: `http://localhost:5173/sync`

## 📁 Project Structure

```
sample_app/
├── backend/
│   ├── agent/
│   │   ├── agno_client.py          # Agno agent configuration
│   │   ├── streaming.py            # Async streaming implementation
│   │   └── sync_streaming.py       # Sync streaming implementation
│   ├── api/
│   │   ├── routes.py               # API endpoints (async & sync)
│   │   └── schemas.py              # Pydantic models
│   ├── models/
│   │   └── chat_run.py             # Chat session management
│   ├── main.py                     # FastAPI application entry
│   ├── config.py                   # Configuration management
│   ├── requirements.txt            # Python dependencies
│   └── .env                        # Environment variables (create this)
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── ChatInput.tsx       # Message input component
    │   │   ├── ChatMessage.tsx     # Message display with markdown
    │   │   └── ChatTranscript.tsx  # Message history
    │   ├── hooks/
    │   │   ├── useSSEChat.ts       # Async chat hook
    │   │   └── useSSEChatSync.ts   # Sync chat hook
    │   ├── styles/
    │   │   └── chat.scss           # SCSS styling
    │   ├── types/
    │   │   └── chat.ts             # TypeScript types
    │   ├── App.tsx                 # Main async chat page
    │   ├── SyncChat.tsx            # Sync chat page
    │   ├── AsyncChat.tsx           # Async chat page
    │   └── main.tsx                # React entry point
    ├── package.json                # Node dependencies
    └── vite.config.ts              # Vite configuration
```

## 🔌 API Endpoints

### Async Endpoints (agent.arun)

- `POST /api/chat` - Create new chat run
- `GET /api/chat/{run_id}/stream` - Stream response (SSE)

### Sync Endpoints (agent.run)

- `POST /api/chat-sync` - Create new sync chat run
- `GET /api/chat-sync/{run_id}/stream` - Stream response (SSE)

## 🎨 Key Features Explained

### 1. Streaming Implementation

- **Async Mode**: Uses `agent.arun()` which creates an async client for true streaming
- **Sync Mode**: Uses `agent.run()` with sync generator for comparison
- **Server-Sent Events**: Real-time chunk delivery from backend to frontend

### 2. Reasoning vs Content

- **Reasoning Content**: AI's thinking process (collapsible)
- **Final Answer**: The actual response
- Both are streamed independently and displayed separately

### 3. Markdown Support

- Full markdown rendering for both reasoning and answers
- Code blocks with syntax highlighting
- Lists, tables, blockquotes, links
- Compact styling with no margins on headings/paragraphs

## 🐛 Troubleshooting

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'agno'`
```bash
# Solution: Ensure virtual environment is activated and dependencies installed
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

**Issue**: `No cookie auth credentials found`
```bash
# Solution: Check your OPENROUTER_API_KEY in .env file
# Ensure it's a valid key from OpenRouter
```

### Frontend Issues

**Issue**: `npm install` fails with peer dependency errors
```bash
# Solution: Use legacy peer deps flag
npm install --legacy-peer-deps
```

**Issue**: Frontend can't connect to backend
```bash
# Solution: Check CORS settings in backend .env
# Ensure frontend URL (http://localhost:5173) is in ALLOWED_ORIGINS
```

**Issue**: Streaming not working
```bash
# Solution: Check browser console for errors
# Ensure backend is running and accessible
# Verify OPENROUTER_API_KEY is valid
```

## 🔒 Security Notes

- **Never commit `.env` files** to version control
- Keep your OpenRouter API key secure
- Use environment variables for all sensitive configuration
- The `.env` file is already in `.gitignore`

## 📝 Development Notes

### Adding New Features

1. **Backend**: Add new endpoints in `api/routes.py`
2. **Frontend**: Create components in `src/components/`
3. **Styling**: Edit `src/styles/chat.scss` (SCSS format)
4. **State Management**: Use hooks in `src/hooks/`

### Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For issues and questions:
- Check the Troubleshooting section above
- Review API documentation at `http://localhost:8000/docs`
- Inspect browser console and backend logs for errors

---

**Built with ❤️ using FastAPI, React, and Agno**

- Python 3.11+
- Node.js 18+
- Agno API key

### Installation

```bash
# Install all dependencies
make install

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Configure backend/.env with your Agno API key
```

### Running

```bash
# Run both servers (backend + frontend)
make dev

# Or run separately:
make backend  # Backend: http://localhost:8000
make frontend # Frontend: http://localhost:5173
```

### Testing

```bash
# Run all tests
make test

# Backend tests only
cd backend && pytest

# Frontend tests only
cd frontend && npm test
```

## Architecture

**3-Layer Separation** (per [constitution](../specs/001-streaming-ai-chat/spec.md)):

1. **Agno Agent Layer** (`backend/agent/`): AI streaming logic
2. **FastAPI Transport Layer** (`backend/api/`): HTTP and SSE endpoints
3. **React UI Layer** (`frontend/src/`): EventSource consumption and rendering

## Endpoints

- `POST /api/chat` - Create new chat run
- `GET /api/chat/{run_id}/stream` - SSE stream for incremental response
- `GET /health` - Health check

## Tech Stack

**Backend**: Python 3.11+, FastAPI 0.104+, Uvicorn 0.24+, Pydantic 2.5+, Agno SDK  
**Frontend**: React 18.2+, TypeScript 5.0+, Vite 5.0+, EventSource API  
**Testing**: pytest 7.4+ (backend), Vitest 1.0+ (frontend)

## Documentation

- [Specification](../specs/001-streaming-ai-chat/spec.md)
- [Implementation Plan](../specs/001-streaming-ai-chat/plan.md)
- [Task Breakdown](../specs/001-streaming-ai-chat/tasks.md)
- [API Contract](../specs/001-streaming-ai-chat/contracts/api-contract.yml)
- [Quickstart Guide](../specs/001-streaming-ai-chat/quickstart.md)

## Development

```bash
# Clean build artifacts
make clean

# Run linters
cd backend && ruff check .
cd frontend && npm run lint

# Type checking
cd backend && mypy .
cd frontend && npm run build  # TypeScript compilation
```

## License

MIT
