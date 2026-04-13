# AI News Portal 🤖📰

A professional AI-powered news aggregation platform that uses autonomous agents to curate the latest AI news from Business, Science, and Coding domains.

## 🏗️ Architecture

- **Frontend**: Next.js 13 (App Router) with Tailwind CSS
- **Backend**: FastAPI with CrewAI autonomous agents
- **LLM**: Google Gemini (gemini-1.5-flash)
- **Database**: PostgreSQL (containerized)
- **Infrastructure**: Docker + Docker Compose

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose installed
- Google AI API Key (for Gemini)

### Setup

1. **Clone the repository** (or navigate to the project directory)

2. **Set up environment variables:**
   ```bash
   cd backend
   cp .env.example .env
   ```
   
   Edit `backend/.env` and add your Google API key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

3. **Build and run with Docker Compose:**
   ```bash
   # From the project root (tenerife-live-news-pro/)
   docker-compose up --build
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 🎯 Features

### Frontend
- 🎨 Modern "Data Terminal" UI with glassmorphism and neon accents
- 📱 Fully responsive (desktop + mobile with hamburger menu)
- 🔍 Real-time search functionality
- 📰 Category-filtered news (Business, Science, Coding)
- 📅 AI Events Calendar
- ✨ Spotlight hover effects and smooth page transitions

### Backend
- 🤖 Multi-agent system (Scout + Journalist)
- 🕵️ Autonomous news discovery
- 📝 AI-generated summaries (TL;DR)
- 💬 Simulated expert opinions
- 🔄 Background task processing

## 🛠️ Development

### Running locally (without Docker)

**Frontend:**
```bash
cd ai-news-portal
npm install
npm run dev
```

**Backend:**
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate # Mac/Linux
pip install -r requirements.txt
python main.py
```

### Triggering the News Agent

Send a POST request to the backend:
```bash
curl -X POST http://localhost:8000/trigger-scout \
  -H "Content-Type: application/json" \
  -d '{"topic": "Artificial Intelligence", "category": "general"}'
```

## 📁 Project Structure

```
tenerife-live-news-pro/
├── ai-news-portal/          # Next.js Frontend
│   ├── app/                 # App Router pages
│   ├── components/          # React components
│   ├── lib/                 # Utilities
│   └── Dockerfile
├── backend/                 # FastAPI Backend
│   ├── agents/              # CrewAI agent definitions
│   ├── tools/               # Agent tools (search, scraping)
│   ├── main.py              # FastAPI entry point
│   └── Dockerfile
└── docker-compose.yml       # Orchestration file
```

## 🔑 Environment Variables

### Backend (.env)
- `GOOGLE_API_KEY`: Your Google AI (Gemini) API key

### Frontend (optional)
- `NEXT_PUBLIC_API_URL`: Backend API URL (default: http://localhost:8000)

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up

# Start in detached mode
docker-compose up -d

# Rebuild images
docker-compose up --build

# Stop all services
docker-compose down

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Remove volumes (fresh start)
docker-compose down -v
```

## 📊 Database

PostgreSQL is included in the Docker Compose setup. Connection details:
- Host: `db` (within Docker network) or `localhost:5432` (from host)
- Database: `ainews`
- User: `user`
- Password: `password`

## 🎨 Design Philosophy

The UI is inspired by "Modern Data Terminals" with:
- Deep Space Blue background (#0f172a)
- Neon Cyan accents for Science
- Electric Purple for Business
- Matrix Green for Coding
- Glassmorphism and subtle animations

## 🤝 Contributing

This is a professional showcase project. Feel free to fork and adapt!

## 📝 License

MIT License
