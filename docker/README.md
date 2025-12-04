# WigleToTAK Docker Release (v6)

Production-ready Docker containerization for WigleToTAK with multi-stage builds, health checks, and Docker Compose orchestration.

## Quick Start

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+ (optional, for simplified deployment)

### Option 1: Docker Compose (Recommended)

```bash
cd docker
docker-compose up -d
```

Access the application at: **http://localhost:8000/**

### Option 2: Docker CLI

```bash
docker build -f docker/Dockerfile -t wigletotak:v6 .
docker run -d \
  --name wigletotak \
  -p 8000:8000 \
  -v $(pwd)/data:/data \
  wigletotak:v6
```

## Configuration

### Environment Variables

Customize via `docker/docker-compose.yml`:

```yaml
environment:
  TAK_SERVER_IP: 192.168.1.100      # TAK Server IP
  TAK_SERVER_PORT: 6666              # TAK Server Port
  MULTICAST_GROUP: 239.2.3.1         # Multicast group
  MULTICAST_PORT: 6969               # Multicast port
```

### Data Volume

WigleCSV files should be mounted to `/data`:

```bash
mkdir -p ./data
cp /path/to/*.wiglecsv ./data/

# Then use "List Files" in the UI with path: /data
```

## File Structure

```
docker/
├── Dockerfile           # Multi-stage production build
├── docker-compose.yml   # Orchestration configuration
├── .dockerignore        # Build context exclusions
└── README.md            # This file
```

## Management

### View Logs
```bash
docker-compose logs -f wigletotak
```

### Stop Container
```bash
docker-compose down
```

### Rebuild Image
```bash
docker-compose build --no-cache
```

## Advanced Features

- **Multi-stage builds:** Optimized image size
- **Health checks:** Automatic container monitoring
- **Volume management:** Persistent data storage
- **Network isolation:** Custom bridge network
- **Resource limits:** CPU and memory constraints (configurable)

## Features

✅ Non-root user execution  
✅ Health check endpoint  
✅ Minimal image size (~150MB)  
✅ Python 3.11-slim base  
✅ CORS enabled for remote TAK servers  
✅ Multicast and TCP/IP support  

## Documentation

For comprehensive deployment and troubleshooting guide, see: `../DOCKER_DEPLOYMENT.md`

## Next Steps

1. Place WigleCSV files in the `data/` directory
2. Run `docker-compose up -d`
3. Open http://localhost:8000 in your browser
4. Configure TAK Server IP/Port in the web UI
5. Select files and start broadcasting

---

**Version:** 6.0  
**Status:** Production Ready
