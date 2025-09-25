# External Backend Deployment Guide

## Authentication Setup

When deploying the DreamBeesArt backend externally, you need to set up API key authentication to secure the API endpoints.

### 1. Set Environment Variables

Create a `.env` file in the backend directory with the following variables:

```bash
# API Authentication - REQUIRED for external deployment
DREAMBEESART_API_KEY="your-secure-random-api-key-here"

# Database Configuration
DATABASE_URL="sqlite:///./dreambeesart.db"

# Model Configuration
MODELS_DIR="./model"
CACHE_DIR="./cache"

# Performance Settings
MAX_CONCURRENT_GENERATIONS=1
MEMORY_LIMIT_MB=8192

# Logging
LOG_LEVEL="INFO"

# CORS Settings (for production, specify your frontend domain)
CORS_ORIGINS="https://your-frontend-domain.com"

# Session Settings
SESSION_EXPIRY_HOURS=24
MAX_SESSIONS=1000
```

### 2. Generate a Secure API Key

Generate a secure random API key:

```bash
# Using Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Using OpenSSL
openssl rand -base64 32

# Using Node.js
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

### 3. Frontend Configuration

Update your frontend's `.env.local` file:

```bash
# External DreamBeesArt API Configuration
DREAMBEESART_API_URL="https://your-backend-domain.com"
DREAMBEESART_API_KEY="your-secure-api-key-here"
```

### 4. Testing Authentication

You can test the authentication setup using the new `/auth/status` endpoint:

```bash
# Test without API key (should return authenticated: false)
curl https://your-backend-domain.com/auth/status

# Test with API key (should return authenticated: true)
curl -H "Authorization: Bearer your-api-key-here" https://your-backend-domain.com/auth/status
```

### 5. Security Considerations

- **Never commit API keys to version control**
- **Use HTTPS in production**
- **Restrict CORS origins to your frontend domain**
- **Rotate API keys regularly**
- **Monitor API usage and implement rate limiting if needed**

### 6. Deployment Checklist

- [ ] Set `DREAMBEESART_API_KEY` environment variable
- [ ] Configure `CORS_ORIGINS` for your frontend domain
- [ ] Update frontend with correct `DREAMBEESART_API_URL` and `DREAMBEESART_API_KEY`
- [ ] Test authentication with `/auth/status` endpoint
- [ ] Verify image generation works with API key authentication
- [ ] Set up SSL/TLS certificates for HTTPS
- [ ] Configure firewall rules appropriately

### 7. Troubleshooting

**Authentication failing:**
- Verify the API key matches exactly between frontend and backend
- Check that the Authorization header is formatted as `Bearer <api-key>`
- Ensure the backend has the `DREAMBEESART_API_KEY` environment variable set

**CORS errors:**
- Update `CORS_ORIGINS` in backend environment to match your frontend domain
- Ensure the frontend is using HTTPS if the backend is HTTPS

**Connection errors:**
- Verify the `DREAMBEESART_API_URL` points to the correct backend domain
- Check firewall and network connectivity
- Ensure the backend is running and accessible
