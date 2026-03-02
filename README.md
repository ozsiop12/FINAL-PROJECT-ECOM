AI-Enabled E-Commerce Platform
A full-stack e-commerce application built with FastAPI, MySQL, Redis, and Streamlit.
The project supports secure user authentication, product browsing/search, favorites, order management, AI shopping assistance, and a bonus machine learning module for spending prediction.

Project Overview
This project simulates a real online shopping system where users can:

Create and manage accounts
Browse and search products with advanced filters
Add items to a temporary shopping cart (TEMP order)
Complete purchases (CLOSE order)
Save favorite items
Chat with an AI shopping assistant
View ML-based spending predictions (bonus feature)
The system is designed using a clear controller-service-repository architecture for maintainability and clean separation of concerns.

Project Logic
1) Authentication & Authorization
Users authenticate with JWT tokens.
Protected endpoints require a valid token.
Order endpoints enforce ownership (a user can only access their own orders).
2) Product Search
Supports single/multi-term search by product name.
Supports numeric filters using operators:
Price: <, >, =
Stock: <, >, =
Returns clean validation errors for invalid query inputs.
3) Order Lifecycle
Each user can have one active TEMP order (shopping cart).
Items can be added/removed while order is TEMP.
TEMP order can be deleted directly.
Purchase is allowed only when business rules are valid:
order status is TEMP
shipping address exists
quantities are valid and stock is sufficient
Successful purchase updates stock and closes the order (status = CLOSE).
4) Favorites
Users can add/remove favorite products.
Favorites are user-specific and protected by auth.
5) AI Chat Assistant
Authenticated users can ask shopping-related questions.
Chat uses current product context from database.
Session-level prompt limit is enforced.
Off-topic responses are intentionally restricted.
6) Machine Learning (Bonus)
Linear Regression model predicts customer total spending.
Model uses historical purchased (CLOSE) orders.
If user has insufficient data, API returns a graceful message.
Model metadata and metrics are exposed through API.
Technology Stack
Backend
FastAPI
Python 3.11
SQLAlchemy + Databases (async)
MySQL
Redis
JWT authentication (python-jose)
Uvicorn
Frontend
Streamlit
AI/ML
OpenAI API (chat assistant)
scikit-learn (Linear Regression)
pandas, numpy, joblib
UCI Online Retail dataset (for training)
DevOps / Environment
Docker + Docker Compose
Virtual environment (venv)
System Architecture
Controller layer: request/response handling and HTTP status mapping
Service layer: business rules and validation
Repository layer: database interaction
Model layer: schema/data models
UI layer: Streamlit pages consuming backend APIs
Key Features
Secure JWT-based login
User-specific order ownership checks
TEMP/CLOSE order state handling
Direct TEMP order deletion
TEMP orders prioritized and visually distinguished in UI
Advanced item search with operators
Graceful API error handling
AI shopping assistant with prompt limits
ML prediction endpoints with fallback behavior for insufficient data
How to Run Locally
1) Prerequisites
Python 3.11+
Docker Desktop
Git
2) Install dependencies
3) Start infrastructure
(or start existing containers manually if already created)

4) Run backend
5) Run frontend
6) Access
Backend docs: http://localhost:8001/docs
Frontend app: Streamlit local URL shown in terminal
API Highlights
Auth: /auth/token
Items: /item, /item/search
Orders: /order/user/{user_id}, /order/{order_id}/items, /order/{order_id}/purchase
Favorites: /customer_favourite/...
Chat: /chat/, /chat/session/{session_id}
ML: /ml/model/info, /ml/predict/me, /ml/predict/user/{user_id}
Testing Strategy
Frontend manual flow tests for real user behavior
Backend API tests via Postman for edge/error/security cases:
auth failures
cross-user authorization
invalid inputs
order state transitions
search validation
ML fallback/success paths
Future Improvements
Add automated unit/integration tests pipeline
Add role-based admin features
Add payment integration
Improve model retraining workflow and monitoring
Add observability/logging dashboard
Author
Final Project – AI Enabled E-Commerce Platform
Built for academic submission with focus on clean architecture, practical business logic, and robust backend behavior.
