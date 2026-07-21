# ============================================================================
# eArztbrief Frontend - React + nginx
# ============================================================================
# Multi-stage build:
# 1. Build React app with Node
# 2. Serve with nginx as non-root user
# ============================================================================

FROM node:20-alpine AS builder
WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source and build
COPY . .
RUN npm run build

# ============================================================================
# Production stage - nginx
# ============================================================================
FROM nginx:alpine

# ============================================
# SECURITY: Create non-root user
# ============================================
RUN apk add --no-cache curl && \
    addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup && \
    chown -R appuser:appgroup /var/cache/nginx && \
    chown -R appuser:appgroup /var/log/nginx && \
    chown -R appuser:appgroup /etc/nginx/conf.d && \
    touch /var/run/nginx.pid && \
    chown appuser:appgroup /var/run/nginx.pid

# Copy built React app from builder
COPY --from=builder --chown=appuser:appgroup /app/dist /usr/share/nginx/html

# nginx config will be mounted via docker-compose (nginx.local.conf for dev)
# Production uses nginx.conf from repository

# Switch to non-root user
USER appuser

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
