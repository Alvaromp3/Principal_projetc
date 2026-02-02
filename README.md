# Gamified Training Web App Starter

A full-stack gamified training platform built with Next.js, Flask, MongoDB, and Auth0 authentication.

## Tech Stack

- **Frontend**: Next.js 14 (TypeScript, App Router)
- **Backend**: Flask (Python) with REST API
- **Database**: MongoDB
- **Authentication**: Auth0 (with Google social connection)
- **Deployment**: Docker Compose for local development

## Features

- User authentication via Auth0 (Google login enabled)
- Scenario-based training system
- Points and scoring system
- Global leaderboard
- User profiles with statistics
- Server-side score validation
- Rate limiting on score submissions
- Secure JWT token verification

## Prerequisites

- Docker and Docker Compose installed
- Auth0 account (free tier works)

## Setup Instructions

### 1. Create Auth0 Application

1. Sign up or log in to [Auth0](https://auth0.com)
2. Create a new tenant (or use existing)
3. Go to **Applications** → **Applications** → **Create Application**
   - Name: `Gamified Training App`
   - Type: **Regular Web Application**
   - Click **Create**
4. In your application settings:
   - **Allowed Callback URLs**: `http://localhost:3000/api/auth/callback`
   - **Allowed Logout URLs**: `http://localhost:3000`
   - **Allowed Web Origins**: `http://localhost:3000`
   - Save changes
5. Go to **Authentication** → **Social** → **Google**
   - Enable Google connection
   - Configure with your Google OAuth credentials (or use Auth0's default)
   - Save
6. Go to **Applications** → **APIs** → **Create API**
   - Name: `Gamified Training API`
   - Identifier: `https://api.your-app.com` (or any unique URL)
   - Signing Algorithm: **RS256**
   - Click **Create**
7. Copy the following values:
   - **Domain** (e.g., `your-tenant.auth0.com`)
   - **Client ID** (from your Application)
   - **Client Secret** (from your Application)
   - **API Identifier** (from your API)

### 2. Configure Environment Variables

#### Backend Environment Variables

1. Copy `backend/.env.example` to `backend/.env`:
   ```bash
   cp backend/.env.example backend/.env
   ```

2. Edit `backend/.env` and fill in:
   ```
   MONGODB_URI=mongodb://mongodb:27017/appdb
   AUTH0_DOMAIN=your-tenant.auth0.com
   AUTH0_AUDIENCE=https://api.your-app.com
   AUTH0_ISSUER=https://your-tenant.auth0.com/
   FRONTEND_URL=http://localhost:3000
   FLASK_ENV=development
   ```

#### Frontend Environment Variables

1. Copy `frontend/.env.example` to `frontend/.env`:
   ```bash
   cp frontend/.env.example frontend/.env
   ```

2. Generate a random 32-character secret for `AUTH0_SECRET`:
   ```bash
   # On Linux/Mac:
   openssl rand -hex 32
   
   # On Windows PowerShell:
   -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
   ```

3. Edit `frontend/.env` and fill in:
   ```
   AUTH0_SECRET=your-generated-32-character-secret
   AUTH0_BASE_URL=http://localhost:3000
   AUTH0_ISSUER_BASE_URL=https://your-tenant.auth0.com
   AUTH0_CLIENT_ID=your-auth0-client-id
   AUTH0_CLIENT_SECRET=your-auth0-client-secret
   AUTH0_AUDIENCE=https://api.your-app.com
   NEXT_PUBLIC_API_BASE_URL=http://localhost:5000
   ```
   
   **Important**: The `AUTH0_AUDIENCE` must match the API identifier you created in Auth0 (same as `AUTH0_AUDIENCE` in backend `.env`).

### 3. Run with Docker Compose

1. Start all services:
   ```bash
   docker-compose up --build
   ```

2. Wait for all services to be ready (MongoDB, backend, and frontend)

3. Open your browser and navigate to:
   ```
   http://localhost:3000
   ```

### 4. First Login

1. Click **Login to Get Started**
2. You'll be redirected to Auth0 Universal Login
3. Choose **Google** to sign in with Google (or use email/password if configured)
4. After authentication, you'll be redirected back to the app

## Project Structure

```
/
├── frontend/              # Next.js frontend application
│   ├── app/              # App Router pages and routes
│   ├── components/       # React components
│   ├── lib/              # Utilities and API client
│   └── types/            # TypeScript type definitions
├── backend/              # Flask backend application
│   ├── app/
│   │   ├── routes/       # API route handlers
│   │   ├── auth.py       # Auth0 JWT verification
│   │   ├── database.py   # MongoDB connection
│   │   └── models.py     # Data models and helpers
│   └── tests/            # Pytest tests
├── docker-compose.yml    # Docker Compose configuration
└── README.md            # This file
```

## API Endpoints

### Public Endpoints

- `GET /api/health` - Health check

### Protected Endpoints (Require JWT)

- `GET /api/me` - Get current user (creates if doesn't exist)
- `GET /api/scenarios` - List all available scenarios
- `POST /api/score` - Submit scenario completion
  - Body: `{ scenario_id: string, completion_time_seconds: number }`
  - Returns: `{ score_delta: number, total_score: number }`
- `GET /api/leaderboard?limit=20` - Get top users by score

## Frontend Pages

- `/` - Landing page (login if not authenticated)
- `/play` - Select and complete scenarios
- `/leaderboard` - View top users by score
- `/profile` - View your profile and statistics

## Score Calculation

Scores are calculated server-side using the formula:
- `base = difficulty * 100`
- `time_bonus = max(0, time_limit_seconds - completion_time_seconds) * 2`
- `score_delta = base + time_bonus`

## Security Features

- JWT token verification using RS256 and JWKS
- Server-side score calculation (client input not trusted)
- Rate limiting on score submissions (1 per minute per user)
- CORS configured for frontend origin only
- Input validation and sanitization
- Environment variables for secrets

## Development

### Running Tests

Backend tests:
```bash
cd backend
pip install -r requirements.txt
pytest
```

### Local Development (without Docker)

#### Backend

```bash
cd backend
pip install -r requirements.txt
python run.py
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

#### MongoDB

Run MongoDB locally or use Docker:
```bash
docker run -d -p 27017:27017 --name mongodb mongo:7
```

## Troubleshooting

### Auth0 Issues

- Ensure callback URLs are correctly configured in Auth0 dashboard
- Check that `AUTH0_AUDIENCE` matches your API identifier in both frontend and backend `.env` files
- Verify `AUTH0_ISSUER` includes the trailing slash
- Make sure the Auth0 API is configured with RS256 signing algorithm
- Ensure the frontend application has access to the API (check API settings in Auth0 dashboard)

### MongoDB Connection Issues

- Ensure MongoDB container is running: `docker ps`
- Check MongoDB logs: `docker logs gamified-training-mongodb`
- Verify `MONGODB_URI` in backend `.env` file

### CORS Errors

- Ensure `FRONTEND_URL` in backend `.env` matches your frontend URL
- Check that frontend is making requests to the correct backend URL

### Access Token Issues

- Verify Auth0 API is configured with RS256 signing
- Check that `AUTH0_AUDIENCE` matches the API identifier
- Ensure the API has the correct permissions configured

## License

MIT
