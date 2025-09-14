# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Architecture Overview

This is an enterprise chat application with a **FastAPI backend** and **Next.js frontend**. The application provides multi-LLM support (OpenAI, Perplexity, Together AI), file processing capabilities, and real-time chat functionality.

### Key Architecture Components

**Backend (FastAPI)**:
- **Services Layer**: Core business logic in `app/services/`
  - `LLMService`: Handles multiple LLM providers with async streaming support
  - `FileProcessingService`: Processes PDFs, DOCX, images, audio, and video files
  - `SearchService`: Web search integration for enhanced responses
- **API Routes**: RESTful endpoints in `app/api/routes/` (chat, files, llm)
- **Database**: SQLAlchemy async ORM with SQLite/PostgreSQL support
- **Real-time**: WebSocket support for streaming responses

**Frontend (Next.js 14)**:
- **App Router**: Modern Next.js structure with TypeScript
- **Real-time UI**: Streaming chat interface with file upload via drag-and-drop
- **Multi-provider**: Dynamic LLM provider and model selection
- **File Processing**: Client-side file uploads with server-side processing

## Development Commands

### Backend Development
```bash
# Setup and run backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.main

# Code formatting
black app/
isort app/

# Run tests (when available)
pytest
```

### Frontend Development
```bash
# Setup and run frontend
cd frontend
npm install
npm run dev        # Development with Turbopack
npm run build      # Production build
npm run start      # Production server
npm run lint       # ESLint

# Development server runs on http://localhost:3000
```

### Docker Development
```bash
# Full stack with Docker Compose
docker-compose up --build
docker-compose up -d --build  # Background

# Development mode (with hot reload)
docker-compose -f docker-compose.dev.yml up --build
```

### Environment Setup
```bash
# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys:
# - OPENAI_API_KEY
# - PERPLEXITY_API_KEY  
# - TOGETHER_API_KEY
```

## API Testing and Documentation
- Backend API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

## File Structure Context

### Backend Core Files
- `app/main.py`: FastAPI application setup, CORS, WebSocket manager
- `app/core/config.py`: Centralized settings with Pydantic
- `app/services/`: Business logic for LLM, file processing, search
- `app/api/routes/`: API endpoints with async database operations
- `app/models/`: SQLAlchemy database models
- `app/schemas/`: Pydantic request/response schemas

### Frontend Core Files
- `src/app/page.tsx`: Main chat interface with provider selection
- `src/app/layout.tsx`: Root layout with Tailwind CSS
- File upload uses react-dropzone with axios for API calls
- Real-time features via socket.io-client

## LLM Integration Notes

The application supports multiple LLM providers through a unified interface:

**OpenAI**: Standard GPT models with vision API support for image analysis
**Perplexity**: Sonar models with built-in web search capabilities  
**Together AI**: Open source models (Llama, Mixtral, etc.)

Each provider has async streaming support and configurable parameters (temperature, max_tokens). File processing includes Whisper integration for audio transcription and GPT-4V for image description.

## Database Architecture

- **Development**: SQLite (`sqlite:///./chat_app.db`)
- **Production**: PostgreSQL via Docker Compose
- **ORM**: SQLAlchemy with async session management
- **Models**: Conversation, Message, FileMetadata, UserPreferences

## WebSocket Implementation

Real-time chat uses FastAPI WebSockets with connection management:
- Connection endpoint: `/ws/{client_id}`
- Handles disconnect/reconnect scenarios
- Broadcasts to multiple clients
- Integrates with streaming LLM responses

## File Processing Capabilities

Supported file types and processing:
- **PDF**: Text extraction via PyPDF2
- **DOCX**: Text and table extraction via python-docx
- **Images**: GPT-4V descriptions + basic metadata
- **Audio**: Whisper transcription (OpenAI API) with Google Speech Recognition fallback
- **Video**: Audio extraction + metadata (duration, resolution, FPS)

## Configuration Notes

Key environment variables:
- `DATABASE_URL`: Database connection string
- `MAX_FILE_SIZE`: File upload limit (default 50MB)
- `ENABLE_WEB_SEARCH`: Toggle search integration
- `DEFAULT_LLM_PROVIDER`: Default provider selection
- `DEBUG`: Development mode toggle

## Development Workflow Notes

1. **Backend Changes**: FastAPI auto-reloads on file changes
2. **Frontend Changes**: Next.js with Turbopack for fast refresh
3. **Database Changes**: Use Alembic for migrations (when implemented)
4. **API Changes**: Update both routes and schemas, check frontend integration
5. **LLM Changes**: Test with all providers, verify streaming functionality

## Common Development Tasks

**Adding New LLM Provider**:
1. Extend `LLMService` with new provider methods
2. Update `config.py` with provider settings
3. Add provider to frontend dropdown options
4. Test both streaming and non-streaming modes

**Adding File Type Support**:
1. Update `allowed_file_types` in config
2. Add processing method to `FileProcessingService` 
3. Test with various file sizes and formats

**Database Model Changes**:
1. Create/update models in `app/models/`
2. Update corresponding schemas in `app/schemas/`
3. Generate and apply Alembic migrations
4. Update API routes to use new models