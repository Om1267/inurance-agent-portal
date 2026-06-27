# Enterprise Insurance Management System

A production-ready Enterprise Insurance Management CRM built with a decoupled architecture.

## Architecture
- **Frontend**: React 19, Vite, TypeScript, Tailwind CSS, Shadcn UI
- **Backend**: Python, Flask, Flask-RESTful, PyMongo
- **Database**: MongoDB Atlas
- **DevOps**: Docker, Docker Compose, Nginx, GitHub Actions

## Requirements
- Node.js 20+
- Python 3.11+
- MongoDB instance (or Atlas)
- Redis (optional but recommended)

## Installation Guide

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Configure the environment variables by copying the example file:
   ```bash
   cp .env.example .env
   # Edit .env with your real credentials
   ```
4. Seed the admin user:
   ```bash
   python seed_admin.py
   ```
5. Run the Flask development server:
   ```bash
   python app.py
   ```

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm ci --legacy-peer-deps
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```

## Deployment Guide (Docker)
The system is fully containerized for production deployment.

1. Ensure `.env` files are configured for production.
2. Run Docker Compose:
   ```bash
   docker-compose up --build -d
   ```
This will start:
- `frontend`: Nginx serving the React SPA on port 80.
- `backend`: Gunicorn serving the Flask API on port 5000.
- `redis`: Redis server for caching.

## Developer Guide
- **Code Style**: Follow PEP-8 for Python and use ESLint/Prettier for TypeScript.
- **REST API Docs**: Once the backend is running, visit `/apidocs/` to view the Swagger/OpenAPI interactive documentation.
- **Roles & Permissions**: Access control is managed via JWT. The application supports four roles: `admin`, `manager`, `agent`, `customer`.

## Features
- **Security**: bcrypt hashing, JWT authentication, RBAC, API Rate Limiting, `.env` secret management.
- **Reporting**: Advanced aggregation queries, PDF & Excel generation.
- **UI/UX**: Responsive glassmorphism design, dark/light mode support, command palette (Cmd+K).

## Testing
To run the automated test suite for the backend:
```bash
cd backend
pytest tests/
```
