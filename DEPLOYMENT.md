# Deployment Guide

This guide covers various deployment options for the FastAPI application.

## Table of Contents

- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Cloud Deployments](#cloud-deployments)

## Local Development

### Prerequisites

- Python 3.10+
- pip
- Virtual environment

### Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your configuration
# At minimum, change SECRET_KEY

# Run application
python app/main.py
```

## Docker Deployment

### Build and Run

```bash
# Build image
docker build -t fastapi-app .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=sqlite:///./app.db \
  -e SECRET_KEY=your-secret-key \
  fastapi-app
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Production Deployment

### Using Gunicorn with Uvicorn Workers

```bash
# Install production dependencies
pip install gunicorn uvicorn[standard]

# Run with multiple workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  --log-level info
```

### Systemd Service (Linux)

Create `/etc/systemd/system/fastapi.service`:

```ini
[Unit]
Description=FastAPI Application
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/fastapi-app
Environment="PATH=/var/www/fastapi-app/venv/bin"
ExecStart=/var/www/fastapi-app/venv/bin/gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable fastapi
sudo systemctl start fastapi
sudo systemctl status fastapi
```

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/fastapi`:

```nginx
upstream fastapi {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://fastapi;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # SSL configuration
    listen 443 ssl http2;
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
}
```

## Kubernetes Deployment

### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi
  template:
    metadata:
      labels:
        app: fastapi
    spec:
      containers:
      - name: fastapi
        image: your-registry/fastapi-app:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: fastapi-secrets
              key: database-url
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: fastapi-secrets
              key: secret-key
        livenessProbe:
          httpGet:
            path: /api/v1/health/live
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health/ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: fastapi-service
spec:
  selector:
    app: fastapi
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Deploy to Kubernetes

```bash
# Apply deployment
kubectl apply -f k8s/deployment.yaml

# Check status
kubectl get pods
kubectl get services

# View logs
kubectl logs -f deployment/fastapi-app
```

## Cloud Deployments

### AWS Elastic Beanstalk

1. Install EB CLI:
```bash
pip install awsebcli
```

2. Initialize:
```bash
eb init -p python-3.11 fastapi-app
```

3. Create environment:
```bash
eb create fastapi-production
```

4. Deploy:
```bash
eb deploy
```

### Google Cloud Run

1. Build and push image:
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/fastapi-app
```

2. Deploy:
```bash
gcloud run deploy fastapi-app \
  --image gcr.io/PROJECT_ID/fastapi-app \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Azure App Service

1. Create resource group:
```bash
az group create --name fastapi-rg --location eastus
```

2. Create app service plan:
```bash
az appservice plan create \
  --name fastapi-plan \
  --resource-group fastapi-rg \
  --sku B1 \
  --is-linux
```

3. Create web app:
```bash
az webapp create \
  --resource-group fastapi-rg \
  --plan fastapi-plan \
  --name fastapi-app \
  --runtime "PYTHON:3.11"
```

4. Deploy:
```bash
az webapp up --name fastapi-app
```

### Heroku

1. Create Procfile:
```
web: gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT
```

2. Deploy:
```bash
heroku create fastapi-app
git push heroku main
```

## Environment Variables

Key environment variables for production:

```bash
# Application
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<generate-secure-key>

# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# Security
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["https://yourdomain.com"]

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

## Database Migrations

Using Alembic for database migrations:

```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Monitoring and Logging

### Application Logs

The application uses structured JSON logging. Configure log aggregation:

- **ELK Stack**: Elasticsearch, Logstash, Kibana
- **CloudWatch**: AWS CloudWatch Logs
- **Stackdriver**: Google Cloud Logging
- **Application Insights**: Azure Monitor

### Health Checks

- Liveness: `/api/v1/health/live`
- Readiness: `/api/v1/health/ready`

### Metrics

Consider adding:
- Prometheus metrics endpoint
- APM tools (New Relic, DataDog, etc.)
- Error tracking (Sentry)

## Security Checklist

- [ ] Change SECRET_KEY to a secure random value
- [ ] Use HTTPS in production
- [ ] Configure proper CORS origins
- [ ] Enable rate limiting
- [ ] Use environment variables for secrets
- [ ] Keep dependencies updated
- [ ] Use database connection pooling
- [ ] Enable security headers
- [ ] Implement proper authentication
- [ ] Use parameterized queries (done via ORM)
- [ ] Regular security audits
- [ ] Implement proper logging
- [ ] Configure firewalls
- [ ] Use strong passwords
- [ ] Regular backups

## Performance Tuning

### Database

- Enable connection pooling
- Create proper indexes
- Use query optimization
- Consider read replicas

### Application

- Use async operations where possible
- Implement caching (Redis)
- Enable gzip compression
- Use CDN for static files

### Infrastructure

- Horizontal scaling (multiple workers)
- Load balancing
- Auto-scaling groups
- CDN for static content

## Backup Strategy

### Database Backups

```bash
# PostgreSQL backup
pg_dump -h localhost -U user -d dbname > backup.sql

# Restore
psql -h localhost -U user -d dbname < backup.sql
```

### Automated Backups

Configure automated daily backups:
- Database snapshots
- File system backups
- Offsite backup storage
- Regular restore testing

## Troubleshooting

### Common Issues

1. **Database connection errors**
   - Check DATABASE_URL
   - Verify database is running
   - Check network connectivity

2. **Authentication failures**
   - Verify SECRET_KEY is set
   - Check token expiration
   - Validate user credentials

3. **Performance issues**
   - Check worker count
   - Monitor database queries
   - Review application logs

### Debug Mode

Only enable in development:

```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

## Support

For deployment issues:
- Check application logs
- Review health check endpoints
- Verify environment variables
- Test database connectivity

