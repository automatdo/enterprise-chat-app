# Enterprise Chat Application

An advanced enterprise-level chat application with multi-LLM support, file processing capabilities, and internet access.

## Features

- 🤖 **Multi-LLM Support**: OpenAI, Perplexity, and Together AI integration
- 📁 **File Processing**: PDF, DOCX, audio, and video file analysis
- 🌐 **Internet Access**: Web search integration for real-time information
- 💬 **Real-time Chat**: WebSocket-based live messaging
- 🎯 **LLM Selection**: Choose between different AI models
- 📊 **File Uploads**: Drag-and-drop file upload with processing
- 🔍 **Search Integration**: Enhanced responses with web search results

## Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - SQL toolkit and ORM
- **SQLite** - Lightweight database for development
- **WebSockets** - Real-time communication
- **Pydantic** - Data validation and settings management

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Headless UI** - Unstyled, accessible UI components
- **React Markdown** - Markdown rendering

### LLM APIs
- **OpenAI** (GPT-4, GPT-3.5-turbo)
- **Perplexity AI** (Sonar models with web access)
- **Together AI** (Open source models)

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### 1. Clone and Setup Environment

```bash
# Clone repository
git clone <repository-url>
cd enterprise-chat-app

# Copy environment file
cp .env.example .env

# Edit .env file with your API keys
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Run backend server
python -m app.main
```

The backend will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Keys Setup

You'll need to obtain API keys for the LLM providers:

1. **OpenAI**: Visit https://platform.openai.com/api-keys
2. **Perplexity**: Visit https://www.perplexity.ai/settings/api
3. **Together AI**: Visit https://api.together.xyz/settings/api-keys

Add these keys to your `.env` file:

```env
OPENAI_API_KEY=your_openai_key_here
PERPLEXITY_API_KEY=your_perplexity_key_here  
TOGETHER_API_KEY=your_together_key_here
```

## Usage

1. **Start Chat**: Open the application and begin typing in the chat interface
2. **Select LLM**: Choose your preferred AI model from the dropdown
3. **Upload Files**: Drag and drop files for analysis (PDF, DOCX, audio, video)
4. **Enable Web Search**: Toggle web search for real-time information
5. **Stream Responses**: Enable streaming for real-time response generation

## API Documentation

Once the backend is running, visit:
- API Documentation: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## Development

### Project Structure

```
enterprise-chat-app/
├── backend/
│   ├── app/
│   │   ├── api/routes/         # API route handlers
│   │   ├── core/              # Configuration and settings
│   │   ├── db/                # Database connection and setup
│   │   ├── models/            # Database models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic services
│   │   └── utils/             # Utility functions
│   ├── tests/                 # Backend tests
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js app directory
│   │   ├── components/       # React components
│   │   ├── lib/             # Utility functions
│   │   └── types/           # TypeScript type definitions
│   └── package.json         # Node.js dependencies
├── shared/                   # Shared types and utilities
├── docs/                    # Documentation
└── docker-compose.yml      # Docker configuration
```

### Available Scripts

**Backend:**
```bash
# Run development server
python -m app.main

# Run tests
pytest

# Format code
black app/
isort app/
```

**Frontend:**
```bash
# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Docker Support

```bash
# Build and run with Docker Compose
docker-compose up --build

# Run in background
docker-compose up -d --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the GitHub repository.