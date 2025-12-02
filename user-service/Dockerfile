# User Service - Production Docker Image

# ============================================
# STAGE 1: Builder (Dependencies)
# ============================================

FROM python:3.11-slim as builder

# WHY multi-stage build?
# - Smaller final image (no build tools in production)
# - Faster builds (Docker layer caching)
# - More secure (fewer packages = smaller attack surface)
#
# IMPACT:
# - Single-stage: 1.2GB image
# - Multi-stage: 300MB image (4x smaller!)

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# WHY --user?
# - Installs to ~/.local (portable to final stage)
# - No root permissions needed

# ============================================
# STAGE 2: Runtime
# ============================================

FROM python:3.11-slim

# Create non-root user
# WHY?
# - Security: Don't run as root (principle of least privilege)
# - If container compromised, attacker has limited permissions
#
# INTERVIEW TIP:
# "Why run containers as non-root?"
# ANSWER: "Defense in depth - limits damage from container escape vulnerabilities."

RUN useradd --create-home --shell /bin/bash appuser

WORKDIR /home/appuser/app

# Copy Python dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy application code
COPY src/ ./src/

# Set PATH for user-installed packages
ENV PATH=/home/appuser/.local/bin:$PATH

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8001

# Health check
# WHY?
# - Kubernetes uses this for liveness probe
# - Docker reports container status (healthy/unhealthy)
#
# PARAMETERS:
# - --interval=30s: Check every 30 seconds
# - --timeout=3s: Fail if check takes >3s
# - --start-period=5s: Wait 5s before first check (app startup)
# - --retries=3: Declare unhealthy after 3 failures

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8001/health')"

# Run app
# WHY uvicorn instead of python -m?
# - Production ASGI server (not development server)
# - Better performance (pre-forking, graceful shutdown)
#
# PARAMETERS:
# - --host 0.0.0.0: Listen on all interfaces (required in Docker)
# - --port 8001: Application port
# - --workers 2: Use 2 worker processes (for 1 CPU container)

CMD ["uvicorn", "src.user_service.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "2"]

# ============================================
# Build & Run Commands
# ============================================

# BUILD:
# docker build -t user-service:latest .

# RUN:
# docker run -p 8001:8001 \
#   -e MONGO_URL=mongodb://mongo:27017 \
#   -e SECRET_KEY=your-secret-key \
#   user-service:latest

# WHY -e for secrets?
# - 12-factor app: Configuration via environment
# - Don't bake secrets into image (security!)
# - Can use Docker secrets/K8s ConfigMap in production

# ============================================
# Production Optimizations
# ============================================

# 1. Use specific Python version (not :latest)
#    FROM python:3.11.6-slim ← Pin version!

# 2. Multi-stage build for smaller images

# 3. Layer caching optimization:
#    - COPY requirements.txt first (changes rarely)
#    - COPY src/ last (changes frequently)

# 4. Security scanning:
#    docker scan user-service:latest
#    trivy image user-service:latest

# 5. Image size optimization:
#    - Use alpine? (smaller but libc differences can cause issues)
#    - Use slim? (good balance)
#    - Use distroless? (most secure, no shell)

# ============================================
# Interview Questions
# ============================================

# Q: "Why multi-stage builds?"
# A: "Smaller images (no build tools), faster builds (caching), more secure."

# Q: "Why not run as root?"
# A: "Security - container escape = limited attacker permissions."

# Q: "How do you pass secrets to Docker?"
# A: "Environment variables, Docker secrets (Swarm), Kubernetes secrets."

# Q: "What's the difference between CMD and ENTRYPOINT?"
# A: "ENTRYPOINT defines the executable, CMD provides default args. CMD can be overridden at runtime."
