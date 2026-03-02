# AI-Enabled E-Commerce Platform

Full-stack e-commerce project built with FastAPI (backend), MySQL + Redis (data layer), and Streamlit (frontend), including AI chat support and a machine learning bonus feature.

## Project Overview

This project simulates a complete shopping platform where users can:

- register and log in with JWT authentication
- browse and search products
- manage favourites
- create and manage shopping cart orders (`TEMP`)
- complete purchases (`CLOSE`)
- interact with an AI shopping assistant
- view ML-based spending predictions (bonus)

The backend follows a layered architecture (`controller -> service -> repository`) for clean business logic and maintainability.

## Core Project Logic

### 1. Authentication & Authorization
- JWT-based login (`/auth/token`)
- protected routes require a valid token
- order routes enforce user ownership (users can only access their own orders)

### 2. Product Search
- multi-term item name search
- numeric filtering by operators (`<`, `>`, `=`) for stock and price
- proper validation for invalid query values/operators

### 3. Order Flow
- users can maintain one active `TEMP` order as cart
- items can be added/removed while order is `TEMP`
- `TEMP` order can be deleted directly
- purchase is allowed only for valid `TEMP` orders
- purchase updates stock and changes status to `CLOSE`

### 4. Favourites
- add/remove favourite items per user
- favourite data is user-specific and secured

### 5. AI Chat Assistant
- authenticated users can send shopping-related prompts
- responses are grounded using current DB products
- per-session prompt limit is enforced

### 6. Machine Learning (Bonus)
- Linear Regression model predicts customer total spending
- prediction features are extracted from purchased (`CLOSE`) order history
- graceful fallback when data is insufficient

## Technology Stack

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy + `databases` (async)
- MySQL
- Redis
- JWT (`python-jose`)

### Frontend
- Streamlit multipage app

### AI / ML
- OpenAI API (chat assistant)
- scikit-learn (Linear Regression)
- pandas, numpy, joblib
- UCI Online Retail dataset

### DevOps
- Docker + Docker Compose

## Project Structure (high level)

- `controller/` - API endpoint layer
- `service/` - business rules and orchestration
- `repository/` - database access
- `model/` - schema and response/request models
- `ui/shopping_app/` - Streamlit frontend
- `ml_model/` - training + predictor code
- `resources/db-migrations/` - SQL initialization/migrations

## Run Locally

### 1) Install dependencies
```bash
pip install -r requirements.txt
```

### 2) Start infrastructure
```bash
docker compose up -d
```

### 3) Run backend
```bash
uvicorn main:app --reload --port 8001
```

### 4) Run frontend
```bash
streamlit run ui/shopping_app/Home.py
```

## Access URLs

- Backend API Docs: `http://localhost:8001/docs`
- Frontend: Streamlit local URL shown in terminal

## Main API Groups

- Auth: `/auth/*`
- Items/Search: `/item/*`
- Orders: `/order/*`
- Favourites: `/customer_favourite/*`
- Chat Assistant: `/chat/*`
- ML: `/ml/*`

## Testing Notes

Tested through:
- frontend user flows (account, search, cart/orders, favourites, chat)
- backend Postman checks for auth, ownership, invalid input, and order state rules
- ML endpoint checks for both prediction success and insufficient-data fallback

---

Final Project Submission - AI-Enabled E-Commerce
