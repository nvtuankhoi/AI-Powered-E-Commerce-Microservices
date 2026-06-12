# AI-Powered E-Commerce Microservices

An end-to-end e-commerce platform built as a microservices system with Django REST services for core commerce workflows, a FastAPI-based AI service for recommendations and chatbot features, Neo4j for graph intelligence, and Nginx as the API gateway.

## Architecture

```text
                           +----------------------+
                           |  Web / Mobile Client |
                           +----------+-----------+
                                      |
                                      v
                           +----------------------+
                           |   Nginx Gateway :80  |
                           +----+----+----+-------+
                                |    |    |
         +----------------------+    |    +-----------------------+
         |                           |                            |
         v                           v                            v
+------------------+      +------------------+         +------------------+
| Frontend :3000   |      | User Service     |         | Product Service  |
| SPA / Vite app   |      | Django :8000     |         | Django :8001     |
+------------------+      +--------+---------+         +--------+---------+
                                   |                            |
                                   v                            v
                           +------------------+         +------------------+
                           | MySQL userdb     |         | PostgreSQL       |
                           | mysql-user       |         | productdb        |
                           +------------------+         +------------------+

+------------------+      +------------------+         +------------------+
| Cart Service     |<---->| Order Service    |<------->| Payment Service  |
| Django :8002     |      | Django :8003     |         | Django :8004     |
+--------+---------+      +----+--------+----+         +--------+---------+
         |                     |        |                        |
         |                     |        v                        v
         |                     |   +------------------+   +------------------+
         |                     |   | Shipping Service |   | PostgreSQL       |
         |                     |   | Django :8005     |   | paymentdb        |
         |                     |   +--------+---------+   +------------------+
         |                     |            |
         |                     |            v
         |                     |   +------------------+
         |                     |   | PostgreSQL       |
         |                     |   | shippingdb       |
         |                     |   +------------------+
         |                     |
         v                     v
+------------------+   +------------------+
| Interaction Svc  |<->| AI Service       |
| Django :8007     |   | FastAPI :8006    |
+--------+---------+   +----+--------+----+
         |                  |        |
         v                  v        v
+------------------+   +---------+  +------------------+
| PostgreSQL       |   | Neo4j   |  | datasets + model |
| interactiondb    |   | :7474   |  | storage          |
+------------------+   | :7687   |  +------------------+
                       +---------+
```

## Services and Ports

| Service | Role | Internal Port | Published Port | Backing Store |
|---|---|---:|---:|---|
| gateway | Reverse proxy and SPA entrypoint | 80 | 80 | - |
| frontend | Client application | 3000 | 3000 | - |
| user-service | Authentication, profiles, RBAC | 8000 | 8000 | MySQL 8 (`mysql-user`) |
| product-service | Catalog, categories, similar items | 8001 | 8001 | PostgreSQL 15 (`postgres-product`) |
| cart-service | Shopping cart and cart item lifecycle | 8002 | 8002 | PostgreSQL 15 (`postgres-cart`) |
| order-service | Checkout orchestration and order lifecycle | 8003 | 8003 | PostgreSQL 15 (`postgres-order`) |
| payment-service | Simulated payment processing | 8004 | 8004 | PostgreSQL 15 (`postgres-payment`) |
| shipping-service | Shipment creation and tracking | 8005 | 8005 | PostgreSQL 15 (`postgres-shipping`) |
| ai-service | Recommendations, chatbot, model admin | 8006 | 8006 | Neo4j + local model volume |
| interaction-service | Behavioral events and analytics | 8007 | 8007 | PostgreSQL 15 (`postgres-interaction`) |
| neo4j | Graph database and browser | 7474 / 7687 | 7474 / 7687 | `neo4j_data` volume |
| mysql-user | User database | 3306 | not published | `mysql_user_data` volume |
| postgres-* | Service databases | 5432 | not published | named volumes |

## Tech Stack

- **API gateway:** Nginx 1.25 Alpine
- **Core microservices:** Django 4.2 + Django REST Framework + drf-spectacular
- **Authentication:** SimpleJWT with role-aware claims (`admin`, `staff`, `customer`)
- **AI service:** FastAPI, Uvicorn, PyTorch, Sentence Transformers, FAISS, Google Gemini client
- **Databases:** MySQL 8, PostgreSQL 15, Neo4j 5
- **Container orchestration:** Docker Compose
- **Frontend contract:** SPA served on port 3000 behind the gateway

## Prerequisites

- Docker Engine 24+
- Docker Compose v2+
- Python 3.10+
- Node.js 20+
- `curl` for smoke tests and AI/admin initialization

## Quick Start

```powershell
git clone "D:\y4assignment\SAD\tieuluanfinal\AI-Powered E-Commerce Microservices" ecom-microservices
cd ecom-microservices
Copy-Item .env.example .env

docker compose -f infrastructure\docker-compose.yml up --build -d
```

Then verify the core containers:

```powershell
docker compose -f infrastructure\docker-compose.yml ps
curl http://localhost/api/ai/health
```

## Data Initialization Sequence

Run the stack first, then initialize data in this order:

1. **Start all containers**
   ```powershell
   docker compose -f infrastructure\docker-compose.yml up --build -d
   ```
2. **Seed default users**
   ```powershell
   docker compose -f infrastructure\docker-compose.yml exec user-service python manage.py seed_data
   ```
3. **Seed product catalog and categories**
   ```powershell
   docker compose -f infrastructure\docker-compose.yml exec product-service python manage.py seed_data
   ```
4. **Seed the Neo4j product + interaction graph from CSV datasets**
   ```powershell
   curl -X POST http://localhost/api/ai/admin/seed-graph
   ```
5. **Build the FAISS semantic index**
   ```powershell
   curl -X POST http://localhost/api/ai/admin/build-index
   ```
6. **Train the LSTM recommender**
   ```powershell
   curl -X POST http://localhost/api/ai/admin/train-lstm
   ```
7. **Train the GNN recommender**
   ```powershell
   curl -X POST http://localhost/api/ai/admin/train-gnn
   ```
8. **Check AI model readiness**
   ```powershell
   curl http://localhost/api/ai/admin/model-status
   ```
9. **After real browsing/cart/order activity exists, sync interaction logs back to Neo4j**
   ```powershell
   curl -X POST http://localhost/api/ai/admin/sync-interactions
   ```

### Seeded Accounts

| Username | Password | Role |
|---|---|---|
| admin | admin123 | admin |
| staff1 | staff123 | staff |
| staff2 | staff123 | staff |
| customer01 ... customer10 | customer123 | customer |

## Individual Service Development Setup

### Common pattern for Django services

Use this flow for `user-service`, `product-service`, `cart-service`, `order-service`, `payment-service`, `shipping-service`, and `interaction-service`.

```powershell
cd .\user-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

Change the directory and port for the other Django services:

| Service | Directory | Run command |
|---|---|---|
| user-service | `user-service` | `python manage.py runserver 0.0.0.0:8000` |
| product-service | `product-service` | `python manage.py runserver 0.0.0.0:8001` |
| cart-service | `cart-service` | `python manage.py runserver 0.0.0.0:8002` |
| order-service | `order-service` | `python manage.py runserver 0.0.0.0:8003` |
| payment-service | `payment-service` | `python manage.py runserver 0.0.0.0:8004` |
| shipping-service | `shipping-service` | `python manage.py runserver 0.0.0.0:8005` |
| interaction-service | `interaction-service` | `python manage.py runserver 0.0.0.0:8007` |

### AI service

```powershell
cd .\ai-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8006 --reload
```

Required local AI environment variables:

```powershell
$env:NEO4J_URI="bolt://localhost:7687"
$env:NEO4J_USER="neo4j"
$env:NEO4J_PASSWORD="password"
$env:GEMINI_API_KEY=""
$env:INTERACTION_SERVICE_URL="http://localhost:8007"
$env:PRODUCT_SERVICE_URL="http://localhost:8001"
$env:MODEL_DIR="./data"
$env:DATASET_DIR="../datasets"
```

### Gateway

```powershell
docker run --rm -p 80:80 -v "${PWD}\gateway\nginx.conf:/etc/nginx/conf.d/default.conf:ro" nginx:1.25-alpine
```

### Frontend

The compose stack expects a frontend container on port `3000` with `VITE_API_BASE=http://localhost/api`. Keep the frontend running on port `3000` so the Nginx gateway can proxy SPA traffic correctly.

## API Reference

### Gateway entrypoint
- Base URL: `http://localhost`
- Public API prefix: `http://localhost/api/...`

### user-service (`/api/auth`, `/api/users`)
- `POST /api/auth/register/` - register a customer account
- `POST /api/auth/login/` - obtain access and refresh tokens
- `POST /api/auth/token/refresh/` - refresh an access token
- `POST /api/auth/logout/` - blacklist a refresh token
- `GET /api/users/me/` - current authenticated user
- `GET /api/users/` - list users (admin only)
- `GET|PUT|PATCH /api/users/{id}/` - user detail / self-update / admin update

### product-service (`/api/products`, `/api/categories`)
- `GET /api/products/` - list active products with pagination, filters, search, ordering
- `POST /api/products/` - create a product (admin/staff)
- `GET /api/products/{id}/` - product detail
- `PUT|PATCH /api/products/{id}/` - update a product (admin/staff)
- `DELETE /api/products/{id}/` - soft-delete a product (admin only)
- `GET /api/products/{id}/similar/` - category-based similar products
- `POST /api/products/bulk-import/` - bulk import/update products (admin only)
- `GET /api/categories/` - list categories
- `POST /api/categories/` - create category (admin only)

### cart-service (`/api/cart`)
- `GET /api/cart/` - get current user cart
- `POST /api/cart/add/` - add a product to cart
- `PUT /api/cart/update/` - update cart item quantity
- `DELETE /api/cart/remove/{item_id}/` - remove a cart item
- `DELETE /api/cart/clear/` - clear the cart
- `GET /api/cart/count/` - total item count in cart

### order-service (`/api/orders`)
- `POST /api/orders/create/` - create an order from the current cart
- `GET /api/orders/` - list orders (admin sees all; customers see their own)
- `GET /api/orders/{id}/` - order detail
- `PUT /api/orders/{id}/status/` - update order status (admin/staff)
- `POST /api/orders/{id}/cancel/` - cancel a pending order

### payment-service (`/api/payment`)
- `POST /api/payment/pay/` - simulate payment for an order
- `GET /api/payment/status/{order_id}/` - get payment status
- `POST /api/payment/refund/{order_id}/` - mark a successful payment as refunded

### shipping-service (`/api/shipping`)
- `POST /api/shipping/create/` - create a shipment
- `GET /api/shipping/status/{order_id}/` - get shipment status and tracking
- `PUT /api/shipping/{id}/update/` - update shipment status and add tracking history

### interaction-service (`/api/interactions`)
- `GET /api/interactions/` - list interaction events with filters (`user_id`, `action`, `from`, `to`)
- `POST /api/interactions/` - create an interaction event
- `GET /api/interactions/summary/{user_id}/` - user behavior summary
- `GET /api/interactions/top-products/` - top 20 products by interaction count
- `GET /api/interactions/export/` - export interactions as CSV

### ai-service (`/api/ai`)
- `GET /api/ai/health` - AI subsystem health check
- `GET /api/ai/recommend?user_id={id}&top_k=10&query=...` - hybrid recommendations
- `GET /api/ai/recommend/trending` - trending products from interaction logs
- `GET /api/ai/recommend/similar/{product_id}?top_k=10` - semantic + graph-based similar products
- `POST /api/ai/chatbot` - AI shopping assistant with optional session history
- `POST /api/ai/admin/seed-graph` - load CSV data into Neo4j
- `POST /api/ai/admin/build-index` - build semantic search index
- `POST /api/ai/admin/train-lstm` - train sequence recommender
- `POST /api/ai/admin/train-gnn` - train graph recommender
- `POST /api/ai/admin/sync-interactions` - sync interaction service data into Neo4j
- `GET /api/ai/admin/model-status` - model/graph readiness

## RBAC Matrix

The current services enforce the following effective access rules:

| Capability | Admin | Staff | Customer |
|---|---|---|---|
| Register / login / refresh token | Yes | Yes | Yes |
| View and edit own profile | Yes | Yes | Yes |
| List all users | Yes | No | No |
| Edit another user | Yes | No | No |
| Browse products and categories | Yes | Yes | Yes |
| Create / update products | Yes | Yes | No |
| Delete products | Yes | No | No |
| Create categories | Yes | No | No |
| Bulk import products | Yes | No | No |
| Manage own cart | Yes | Yes | Yes |
| Create order from own cart | Yes | Yes | Yes |
| View all orders | Yes | No | No |
| View own orders | Yes | Yes (own only) | Yes |
| Update order status | Yes | Yes | No |
| Cancel pending own order | Yes | Yes (own only) | Yes |
| Trigger AI admin endpoints | Technically yes | Technically yes | Technically yes |

> **Security note:** payment, shipping, interaction, and AI admin endpoints are currently reachable without role checks at the service layer. In production, restrict them behind private networking, gateway rules, or additional authentication middleware.

## Environment Variables Reference

| Variable | Used By | Default / Example | Purpose |
|---|---|---|---|
| `SECRET_KEY` | user, product, cart, order, payment | `django-dev-secret-key-change-in-production` | JWT signing and Django secret |
| `GEMINI_API_KEY` | ai-service | empty | Gemini chatbot/reasoning integration |
| `DB_HOST` | Django services | service-specific host | Database hostname |
| `DB_NAME` | Django services | `userdb`, `productdb`, `cartdb`, `orderdb`, `paymentdb`, `shippingdb`, `interactiondb` | Database name |
| `DB_USER` | Django services | service-specific user | Database username |
| `DB_PASSWORD` | Django services | service-specific password | Database password |
| `DB_PORT` | Django services | `3306` or `5432` | Database port |
| `DEBUG` | Django services | `True` | Development mode toggle |
| `PRODUCT_SERVICE_URL` | cart, ai | `http://product-service:8001` | Product service base URL |
| `INTERACTION_SERVICE_URL` | cart, order, ai | `http://interaction-service:8007` | Interaction service base URL |
| `CART_SERVICE_URL` | order | `http://cart-service:8002` | Cart service base URL |
| `PAYMENT_SERVICE_URL` | order | `http://payment-service:8004` | Payment service base URL |
| `SHIPPING_SERVICE_URL` | order | `http://shipping-service:8005` | Shipping service base URL |
| `NEO4J_URI` | ai-service | `bolt://neo4j:7687` | Neo4j Bolt endpoint |
| `NEO4J_USER` | ai-service | `neo4j` | Neo4j username |
| `NEO4J_PASSWORD` | ai-service | `password` | Neo4j password |
| `MODEL_DIR` | ai-service | `/app/data` | Persisted AI model directory |
| `DATASET_DIR` | ai-service | `/app/datasets` | Mounted dataset location |
| `VITE_API_BASE` | frontend | `http://localhost/api` | Frontend API gateway base URL |
| `NEO4J_AUTH` | neo4j container | `neo4j/password` | Neo4j bootstrap credentials |
| `DB_ROOT_PASSWORD` | environment seed file | `rootpass` | MySQL root password reference |

## Example cURL Flows

### 1) Register a customer

```bash
curl -X POST http://localhost/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_customer",
    "email": "demo_customer@example.com",
    "password": "demoPass123",
    "first_name": "Demo",
    "last_name": "Customer",
    "phone": "0900000000",
    "address": "123 Nguyen Hue, Ho Chi Minh City",
    "avatar_url": "https://example.com/avatar.png"
  }'
```

### 2) Login with seeded data

```bash
curl -X POST http://localhost/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "customer01",
    "password": "customer123"
  }'
```

### 3) Browse products

```bash
curl "http://localhost/api/products/?search=shirt&ordering=-created_at"
```

### 4) Add a product to cart

```bash
TOKEN=$(python -c "import requests; print(requests.post('http://localhost/api/auth/login/', json={'username':'customer01','password':'customer123'}).json()['access'])")

curl -X POST http://localhost/api/cart/add/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

### 5) Checkout

```bash
TOKEN=$(python -c "import requests; print(requests.post('http://localhost/api/auth/login/', json={'username':'customer01','password':'customer123'}).json()['access'])")

curl -X POST http://localhost/api/orders/create/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "shipping_address": "123 Nguyen Hue, Ho Chi Minh City",
    "shipping_name": "Demo Customer",
    "shipping_phone": "0900000000",
    "payment_method": "cod",
    "note": "Call before delivery"
  }'
```

### 6) Ask for AI recommendations

```bash
curl "http://localhost/api/ai/recommend?user_id=1&top_k=5&query=laptop"
```

### 7) Chat with the shopping assistant

```bash
curl -X POST http://localhost/api/ai/chatbot \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I need a lightweight laptop for university and coding.",
    "user_id": 1,
    "session_id": "demo-session-001",
    "chat_history": []
  }'
```

### 8) Fetch trending products

```bash
curl http://localhost/api/ai/recommend/trending
```

## Verification Checklist

- [ ] `docker compose -f infrastructure\docker-compose.yml config` succeeds
- [ ] `docker compose -f infrastructure\docker-compose.yml up --build -d` starts all required containers
- [ ] `curl http://localhost/api/ai/health` returns `status: ok`
- [ ] `user-service` migrations complete and `seed_data` creates default accounts
- [ ] `product-service` migrations complete and `seed_data` loads categories/products
- [ ] `POST /api/auth/login/` returns JWT tokens for a seeded user
- [ ] `GET /api/products/` returns a paginated product list
- [ ] `POST /api/cart/add/` works with a valid Bearer token
- [ ] `POST /api/orders/create/` creates an order and clears the cart
- [ ] `GET /api/ai/recommend/trending` returns products after interaction data exists
- [ ] `POST /api/ai/admin/seed-graph`, `build-index`, `train-lstm`, and `train-gnn` complete successfully
- [ ] Neo4j Browser is reachable at `http://localhost:7474`

## Operations Notes

- Start the stack from the repository root with `docker compose -f infrastructure\docker-compose.yml ...` or change into `infrastructure` before running Compose.
- The gateway configuration lives at `gateway/nginx.conf` and is mounted into the `gateway` container as the active Nginx site.
- The AI service mounts `datasets` read-only and persists trained artifacts inside the `ai_model_data` volume.
- MySQL and PostgreSQL databases are intentionally private to the Docker network; only Neo4j, the gateway, the frontend, and app service ports are published.
