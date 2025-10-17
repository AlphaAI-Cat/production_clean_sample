# FastAPI Production-Ready Application

A comprehensive, production-ready FastAPI application demonstrating FAANG-level standards, best practices, and clean architecture principles.

## 🚀 Features

- **Clean Architecture**: Separation of concerns with models, schemas, repositories, services, and API layers
- **Authentication & Authorization**: JWT-based authentication with role-based access control (RBAC)
- **User Management**: Complete CRUD operations for users with profile management
- **Product Catalog**: Product and category management with inventory tracking
- **Order Processing**: Full order lifecycle management with payment tracking and status transitions
- **Health Checks**: Kubernetes-ready liveness and readiness probes
- **API Versioning**: Structured versioning for backward compatibility
- **Comprehensive Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Security Best Practices**: 
  - Password hashing with bcrypt
  - JWT token authentication
  - OWASP security headers
  - Input validation with Pydantic
  - SQL injection protection with SQLAlchemy ORM
- **Logging**: Structured JSON logging with correlation IDs
- **Rate Limiting**: Built-in request rate limiting
- **Error Handling**: Consistent error responses with detailed information
- **Database**: SQLAlchemy ORM with repository pattern
- **Testing Ready**: Structure supports unit and integration testing
- **Production Ready**: 
  - Environment-based configuration
  - Database connection pooling
  - Proper exception handling
  - Request/response validation

## 📋 Requirements

- Python 3.10+
- pip (Python package manager)
- Virtual environment (recommended)

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd cursor_enabled_production
```

### 2. Create and activate virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your configuration
# At minimum, change the SECRET_KEY:
# SECRET_KEY=your-secure-secret-key-here
```

### 5. Run the application

```bash
# Development mode (with auto-reload)
python app/main.py

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

The API will be available at: `http://localhost:8000`

## 📚 API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🏗️ Project Structure

```
app/
├── __init__.py
├── main.py                      # Application entry point
├── config/
│   ├── __init__.py
│   └── settings.py             # Configuration management
├── core/
│   ├── __init__.py
│   ├── exceptions.py           # Custom exception classes
│   ├── security.py             # Authentication & authorization
│   ├── middleware.py           # Custom middleware
│   └── logging_config.py       # Logging configuration
├── models/
│   ├── __init__.py
│   ├── base.py                 # Base model class
│   ├── user.py                 # User model
│   ├── product.py              # Product & Category models
│   └── order.py                # Order & OrderItem models
├── schemas/
│   ├── __init__.py
│   ├── base.py                 # Base schemas (pagination, etc.)
│   ├── user.py                 # User schemas
│   ├── product.py              # Product schemas
│   └── order.py                # Order schemas
├── repositories/
│   ├── __init__.py
│   ├── base.py                 # Base repository
│   ├── user.py                 # User repository
│   ├── product.py              # Product repository
│   └── order.py                # Order repository
├── services/
│   ├── __init__.py
│   ├── base.py                 # Base service
│   ├── user.py                 # User service
│   ├── product.py              # Product service
│   └── order.py                # Order service
├── api/
│   ├── __init__.py
│   ├── dependencies.py         # Dependency injection
│   └── v1/
│       ├── __init__.py
│       ├── router.py           # API v1 router
│       └── endpoints/
│           ├── __init__.py
│           ├── health.py       # Health check endpoints
│           ├── auth.py         # Authentication endpoints
│           ├── users.py        # User endpoints
│           ├── products.py     # Product endpoints
│           └── orders.py       # Order endpoints
└── utils/
    ├── __init__.py
    ├── validators.py           # Validation utilities
    └── helpers.py              # Helper functions
```

## 🔐 Authentication

### Register a new user

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "SecurePass123",
    "confirm_password": "SecurePass123",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123"
  }'
```

### Use the token

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🎯 API Endpoints

### Health Checks
- `GET /api/v1/health` - Basic health check
- `GET /api/v1/health/live` - Liveness probe
- `GET /api/v1/health/ready` - Readiness probe
- `GET /api/v1/health/ping` - Simple ping

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/logout` - Logout user

### Users
- `GET /api/v1/users` - List all users (admin/manager)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `DELETE /api/v1/users/{user_id}` - Delete user (admin)
- `POST /api/v1/users/{user_id}/activate` - Activate user (admin)
- `POST /api/v1/users/{user_id}/deactivate` - Deactivate user (admin)
- `POST /api/v1/users/me/change-password` - Change password

### Products
- `GET /api/v1/products` - List all products (with filters)
- `GET /api/v1/products/featured` - Get featured products
- `GET /api/v1/products/low-stock` - Get low stock products (manager/admin)
- `GET /api/v1/products/{product_id}` - Get product by ID
- `POST /api/v1/products` - Create product (manager/admin)
- `PUT /api/v1/products/{product_id}` - Update product (manager/admin)
- `DELETE /api/v1/products/{product_id}` - Delete product (manager/admin)
- `POST /api/v1/products/{product_id}/stock` - Update stock (manager/admin)

### Categories
- `GET /api/v1/categories` - List all categories
- `GET /api/v1/categories/root` - Get root categories
- `GET /api/v1/categories/{category_id}` - Get category by ID
- `GET /api/v1/categories/{category_id}/subcategories` - Get subcategories
- `POST /api/v1/categories` - Create category (manager/admin)
- `PUT /api/v1/categories/{category_id}` - Update category (manager/admin)
- `DELETE /api/v1/categories/{category_id}` - Delete category (manager/admin)

### Orders
- `GET /api/v1/orders` - List all orders (manager/admin)
- `GET /api/v1/orders/me` - Get my orders
- `GET /api/v1/orders/status/{status}` - Get orders by status (manager/admin)
- `GET /api/v1/orders/{order_id}` - Get order by ID
- `POST /api/v1/orders` - Create order
- `PUT /api/v1/orders/{order_id}` - Update order (manager/admin)
- `PATCH /api/v1/orders/{order_id}/status` - Update order status (manager/admin)
- `PATCH /api/v1/orders/{order_id}/payment` - Update payment status (manager/admin)
- `POST /api/v1/orders/{order_id}/cancel` - Cancel order
- `GET /api/v1/orders/analytics/revenue` - Get total revenue (manager/admin)

## 🔒 Role-Based Access Control

- **Admin**: Full access to all endpoints
- **Manager**: Can manage products, categories, orders, and view users
- **User**: Can view products, manage own profile, and create orders
- **Guest**: Public read-only access (no authentication required)

## 🏛️ Architecture Patterns

### Clean Architecture Layers

1. **Models** (Domain Layer): Business entities and database models
2. **Schemas** (DTO Layer): Data transfer objects with validation
3. **Repositories** (Data Layer): Data access abstraction
4. **Services** (Business Layer): Business logic and orchestration
5. **API** (Presentation Layer): HTTP endpoints and routing

### Design Patterns Used

- **Repository Pattern**: Abstracts data access logic
- **Service Layer Pattern**: Encapsulates business logic
- **Dependency Injection**: Loose coupling between components
- **Factory Pattern**: Application creation and configuration
- **Strategy Pattern**: Different authentication strategies
- **Observer Pattern**: Middleware chain execution

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_users.py

# Run with verbose output
pytest -v
```

## 🚀 Deployment

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/dbname
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: dbname
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Kubernetes

Ready for Kubernetes deployment with health check endpoints:
- Liveness probe: `/api/v1/health/live`
- Readiness probe: `/api/v1/health/ready`

## 📊 Monitoring

The application includes:
- Structured JSON logging with correlation IDs
- Health check endpoints for monitoring
- Request/response timing in headers
- Built-in error tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 👨‍💻 Best Practices Implemented

✅ Clean Architecture with separation of concerns  
✅ SOLID principles  
✅ Dependency Injection  
✅ Repository Pattern for data access  
✅ Service Layer for business logic  
✅ Comprehensive error handling  
✅ Input validation with Pydantic  
✅ JWT authentication with refresh tokens  
✅ Role-based access control  
✅ Rate limiting  
✅ Security headers (OWASP recommendations)  
✅ Structured logging  
✅ API versioning  
✅ Comprehensive documentation  
✅ Health checks for Kubernetes  
✅ Environment-based configuration  
✅ Database connection pooling  
✅ Password hashing with bcrypt  
✅ SQL injection protection  
✅ CORS configuration  
✅ Request/response validation  
✅ Pagination support  
✅ Filtering and search capabilities  

## 🎓 Learning Resources

This application demonstrates:
- FastAPI framework best practices
- Python async/await patterns
- SQLAlchemy ORM usage
- Pydantic validation
- JWT authentication
- REST API design
- Database design and relationships
- Clean code principles
- Production deployment considerations

## 📧 Support

For questions or issues, please open an issue on the repository.

