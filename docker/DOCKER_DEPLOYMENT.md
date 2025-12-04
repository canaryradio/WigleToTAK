# WigleToTAK Docker Deployment Guide (v6)

This guide covers deploying WigleToTAK v6 using Docker as an all-in-one containerized solution.

## Prerequisites

- **Docker** (20.10+) and **Docker Compose** (2.0+)
- Network access to your TAK server or multicast group
- WigleCSV files to process

## Quick Start

### 1. Build and Run with Docker Compose (Recommended)

```bash
# Clone or navigate to the WigleToTAK repository
cd WigleToTAK

# Build the Docker image
docker-compose build

# Start the container
docker-compose up -d

# View logs
docker-compose logs -f wigletotak
```

The application will be available at: `http://localhost:8000/`

### 2. Run with Docker CLI

```bash
# Build the image
docker build -t wigletotak:v6 .

# Run the container
docker run -d \
  --name wigletotak \
  -p 8000:8000 \
  -v $(pwd)/data:/data \
  wigletotak:v6

# View logs
docker logs -f wigletotak
```

## Configuration

### Environment Variables

You can override default settings by passing environment variables:

```bash
docker-compose up -d \
  -e TAK_SERVER_IP=192.168.1.100 \
  -e TAK_SERVER_PORT=6666 \
  -e MULTICAST_GROUP=239.2.3.1 \
  -e MULTICAST_PORT=6969
```

### Docker Compose Configuration

Edit `docker-compose.yml` to customize:

```yaml
ports:
  - "8000:8000"  # Change host port if needed

volumes:
  - ./data:/data  # Mount your WigleCSV files here

environment:
  TAK_SERVER_IP: 0.0.0.0
  TAK_SERVER_PORT: 6666
```

### Volume Mounting

**Data Directory:**
- Mount your WigleCSV files to `/data` inside the container
- This allows the web UI to browse and select files

```bash
docker run -d \
  --name wigletotak \
  -p 8000:8000 \
  -v /path/to/wigle/files:/data \
  wigletotak:v6
```

## Usage

### Via Web UI

1. Open `http://localhost:8000` in your browser
2. Configure TAK Server settings (IP/Port)
3. Use "List Files" to browse mounted WigleCSV files
4. Select a file and click "Start Broadcast"
5. Monitor the broadcast in your TAK application

### Selecting Files

Files should be placed in a directory on your host machine:

```bash
# Create data directory
mkdir -p ./data

# Place your .wiglecsv files
cp /path/to/wigle/data/*.wiglecsv ./data/

# Start container with volume mount
docker-compose up -d
```

Then in the web UI, set the directory to `/data` and click "List Files".

## Advanced Configuration

### Network Mode

For multicast or network requirements, use host network mode:

```bash
docker run -d \
  --name wigletotak \
  --network host \
  -v ./data:/data \
  wigletotak:v6
```

**Note:** Host network mode shares the host's network stack. Not available on Docker Desktop on macOS/Windows by default.

### Port Mapping

If port 8000 is already in use:

```bash
docker run -d \
  --name wigletotak \
  -p 8080:8000 \
  -v ./data:/data \
  wigletotak:v6

# Access at http://localhost:8080
```

### Resource Limits

Limit CPU and memory usage:

```bash
docker-compose.yml:
services:
  wigletotak:
    ...
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 512M
        reservations:
          cpus: '1'
          memory: 256M
```

## Management Commands

### Check Container Status

```bash
# View running containers
docker ps | grep wigletotak

# View container logs
docker logs wigletotak

# View real-time logs
docker logs -f wigletotak

# Inspect container details
docker inspect wigletotak
```

### Stop and Remove

```bash
# Stop container
docker stop wigletotak

# Remove container
docker rm wigletotak

# Remove image
docker rmi wigletotak:v6

# Clean up with Compose
docker-compose down

# Clean up including volumes
docker-compose down -v
```

### Restart Container

```bash
# With Docker CLI
docker restart wigletotak

# With Docker Compose
docker-compose restart wigletotak
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs for errors
docker logs wigletotak

# Verify image exists
docker images | grep wigletotak

# Rebuild image
docker-compose build --no-cache
```

### Connection Issues

```bash
# Test connectivity from inside container
docker exec wigletotak python -c "import socket; print(socket.gethostbyname('localhost'))"

# Check network
docker network inspect wigletotak-network
```

### File Access Issues

```bash
# Verify volume is mounted
docker inspect wigletotak | grep -A 10 Mounts

# Check file permissions on host
ls -la ./data/

# Verify files in container
docker exec wigletotak ls -la /data
```

## Production Deployment

### Docker Registry

Push to your registry:

```bash
docker tag wigletotak:v6 your-registry.com/wigletotak:v6
docker push your-registry.com/wigletotak:v6
```

### Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name wigletotak.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker Swarm or Kubernetes

For orchestration, use the standard compose format. Kubernetes example:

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
        hostPath:
          path: /mnt/wigle-data
```

## Data Persistence

By default, settings (whitelist/blacklist) are stored in container memory and lost on restart.

**To persist data**, modify the Python application to use a database or JSON file storage:

1. Mount a volume at `/app/data`:
   ```yaml
   volumes:
     - wigletotak-data:/app/data
   ```

2. Update `WigletoTAK.py` to save state to `/app/data/state.json`

3. Load state on startup

See the application's development notes for more details.

## Performance Tuning

### Analysis Modes

- **Real-time:** Lower latency, good for live feeds
- **Post-collection:** Processes in chunks, better for large files

### Multicast vs TAK Server

- **Multicast:** Requires network support, faster but requires compatible network
- **TAK Server:** More reliable, recommended for production

### Network Optimization

```bash
# Enable IP forwarding (Linux)
sudo sysctl -w net.ipv4.ip_forward=1

# Adjust buffer sizes if needed
docker run -d \
  --sysctl net.core.rmem_max=134217728 \
  --sysctl net.core.wmem_max=134217728 \
  wigletotak:v6
```

## Logs and Monitoring

### Enable Debug Logging

Modify the Dockerfile to change log level:

```dockerfile
ENV LOG_LEVEL=DEBUG
```

Or modify `WigletoTAK.py` before building.

### Log Management

With Docker Compose, logs are managed by Docker's logging driver. Configure in compose:

```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

## Support

For issues or questions:

1. Check the logs: `docker logs wigletotak`
2. Review the main README.md
3. Open an issue on the GitHub repository

---

**Version:** 6.0  
**Last Updated:** 2025-12-04
