# Docker Release - WigleToTAK v6

## Overview

The Docker release provides a containerized, production-ready deployment of WigleToTAK with:
- **141MB** optimized image size using multi-stage builds
- Health checks for automatic monitoring
- Volume management for persistent data
- Docker Compose orchestration
- Non-root execution
- Network isolation

---

## Quick Start

### 1. Build & Run (One Command)

```bash
cd docker
docker-compose up -d
```

Your application is now running at: **http://localhost:8000**

### 2. Verify Deployment

```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs -f wigletotak

# Test health endpoint
curl http://localhost:8000/
```

### 3. Add WigleCSV Files

```bash
# Create data directory (if not exists)
mkdir -p ../data

# Copy your .wiglecsv files
cp /path/to/wigle/data/*.wiglecsv ../data/

# In the web UI, use path: /data
```

---

## Architecture

### File Structure

```
docker/
├── Dockerfile           # Production-grade multi-stage build
├── docker-compose.yml   # Container orchestration
├── .dockerignore        # Build context optimization
└── README.md            # This file
```

### Image Specifications

- **Base:** Python 3.11-slim
- **Size:** ~141MB (compressed)
- **User:** Non-root (security best practice)
- **Ports:** 8000 (FastAPI)
- **Volumes:** /data (WigleCSV files)

---

## Configuration

### Environment Variables

Edit `docker-compose.yml`:

```yaml
environment:
  TAK_SERVER_IP: 192.168.1.100      # Your TAK server
  TAK_SERVER_PORT: 6666              # TAK server port
  MULTICAST_GROUP: 239.2.3.1         # Multicast address
  MULTICAST_PORT: 6969               # Multicast port
```

### Port Mapping

To use a different port (e.g., 8080):

```yaml
ports:
  - "8080:8000"  # Access at http://localhost:8080
```

### Custom Network

To connect with other containers:

```bash
docker run -d \
  --name wigletotak \
  --network my-custom-network \
  -p 8000:8000 \
  -v ./data:/data \
  wigletotak:v6
```

---

## Management

### Common Commands

```bash
# Start
docker-compose up -d

# Stop
docker-compose stop

# Restart
docker-compose restart

# View logs (last 50 lines)
docker-compose logs --tail=50

# View live logs
docker-compose logs -f

# Remove container (keeps image)
docker-compose down

# Remove everything (container + image + volumes)
docker-compose down -v

# Rebuild image
docker-compose build --no-cache
```

### Using Docker CLI Directly

```bash
# Build
docker build -f docker/Dockerfile -t wigletotak:v6 .

# Run
docker run -d \
  --name wigletotak \
  -p 8000:8000 \
  -v $(pwd)/data:/data \
  wigletotak:v6

# Stop
docker stop wigletotak

# Remove
docker rm wigletotak

# Clean up unused images
docker image prune
```

---

## Advanced Usage

### Host Network Mode

For multicast or special network requirements:

```bash
docker run -d \
  --name wigletotak \
  --network host \
  -v ./data:/data \
  wigletotak:v6
```

**Note:** Not available on Docker Desktop (macOS/Windows)

### Resource Limits

In `docker-compose.yml`:

```yaml
services:
  wigletotak:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 512M
        reservations:
          cpus: '1'
          memory: 256M
```

### Persistent Configuration

To persist whitelist/blacklist across restarts, mount a volume:

```yaml
volumes:
  - ./data:/data
  - ./config:/app/config  # For future config persistence
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs wigletotak

# Common issues:
# - Port 8000 already in use: change port mapping
# - Volume permissions: ensure ./data directory exists and is readable
```

### Can't Access Web UI

```bash
# Verify container is running
docker ps | grep wigletotak

# Test connection
curl -v http://localhost:8000/

# Check network
docker network inspect wigletotak-network
```

### File Not Found

```bash
# Verify files are in ./data
ls -la ./data/

# Check inside container
docker exec wigletotak ls -la /data
```

### Performance Issues

- **High CPU:** Reduce chunk size or add delays in UI settings
- **Memory:** Check with `docker stats`
- **Network:** Verify multicast support on your network

---

## Production Deployment

### Registry Push

```bash
# Tag for registry
docker tag wigletotak:v6 myregistry.com/wigletotak:v6

# Push
docker push myregistry.com/wigletotak:v6

# Pull on deployment machine
docker pull myregistry.com/wigletotak:v6
```

### Docker Swarm

```bash
docker service create \
  --name wigletotak \
  -p 8000:8000 \
  --mount type=volume,source=wigle-data,target=/data \
  wigletotak:v6
```

### Kubernetes Example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: wigletotak
spec:
  replicas: 1
  selector:
    matchLabels:
      app: wigletotak
  template:
    metadata:
      labels:
        app: wigletotak
    spec:
      containers:
      - name: wigletotak
        image: wigletotak:v6
        ports:
        - containerPort: 8000
        volumeMounts:
        - name: wigle-data
          mountPath: /data
      volumes:
      - name: wigle-data
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: wigletotak-service
spec:
  selector:
    app: wigletotak
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

---

## What's Next?

### For Executable Release (v6 Phase 2)

We can create:
- **PyInstaller Bundle:** Standalone Windows/Linux/macOS executable
- **Auto-updater:** Built-in update checking
- **System Integration:** Desktop shortcuts, file associations
- **Installer:** Windows MSI, macOS DMG, Linux AppImage

Would you like to proceed with the executable release now?

---

## Support

For issues:

1. Check container logs: `docker-compose logs wigletotak`
2. Review `DOCKER_DEPLOYMENT.md` for detailed documentation
3. Open an issue on GitHub

---

**Docker Release v6.0 - Production Ready**  
**Build Date:** 2025-12-04  
**Image Size:** 141MB  
**Base:** Python 3.11-slim
