# Docker Adapter

A Python library that enables health checking and graceful shutdown handling for Docker containers.

## Overview

Docker Adapter provides a minimal abstraction layer for containerized applications. It handles:

- **Health Checks**: Responds to Docker health check probes on a configurable port.
- **Graceful Shutdown**: Listens for `SIGINT` and `SIGTERM` signals and provides a global event for clean application termination.

## Purpose

When running applications in Docker, it's important to:
1. Respond to Docker's health check probes to indicate the container is running properly.
2. Handle shutdown signals gracefully to allow in-flight requests to complete.

Docker Adapter handles the boilerplate for these concerns.

## Usage

### Basic Setup

Import and use the `dockeradapter` module in your application:

```python
import threading
from dockeradapter import dockeradapter

def main():
    # Your application code here
    print("Application started")
    
    # Wait for a shutdown signal
    dockeradapter.kill.wait()
    print("Shutting down gracefully...")

if __name__ == '__main__':
    main()
```

### Configuration

Docker Adapter uses environment variables for configuration:

- `HEALTH_HOST` (default: `127.0.0.1`): Host to bind the health check server to
- `HEALTH_PORT` (default: `8080`): Port to bind the health check server to

These variables can be overridden when running your container. For example:

```bash
docker run -e HEALTH_HOST=0.0.0.0 -e HEALTH_PORT=9000 my-app
```

### What Happens Automatically

1. A background thread starts listening on `HEALTH_HOST:HEALTH_PORT` for health check requests
2. When a connection arrives on the health check port, it responds with `OK`
3. When the container receives a shutdown signal (`SIGINT` or `SIGTERM`), the `kill` event is set
4. Your application can wait on `dockeradapter.kill.wait()` to react to the shutdown signal

### Docker Image Requirements

Your Docker image must include `netcat` so that the container can perform its own health checks. This is required by the Docker Compose health check configuration.

For example, when using `python:3.x-alpine` as a base image, add this to your Dockerfile:

```dockerfile
RUN apk add --no-cache netcat-openbsd
```

For other base images, use the appropriate package manager:

- **Debian/Ubuntu**: `apt-get install -y netcat-traditional`
- **Alpine**: `apk add --no-cache netcat-openbsd`
- **CentOS/RHEL**: `yum install -y nmap-ncat`

## Implementation Details

### Health Check

The health check runs in a daemon thread that:
1. Creates a TCP server socket
2. Listens for incoming connections
3. Responds with `OK` to each connection
4. Continues indefinitely

### Signal Handling

Docker Adapter registers handlers for:
- `SIGINT`: Ctrl+C from terminal
- `SIGTERM`: Standard Docker stop signal

When either is received, the global `kill` event is set, signaling your application to shut down.

### Thread Safety

The `kill` event is thread-safe (it's a `threading.Event`), so you can safely check or wait on it from multiple threads.

## Example: Borkserver

The included example is a simple TCP echo server called "borkserver" that demonstrates Docker Adapter in action.

### What It Does

Borkserver listens for TCP connections and echoes back whatever you send, appended with `, bork, bork, bork`.

For example, if you send `hello`, it responds with `hello, bork, bork, bork`.

### Running the Example

#### Prerequisites

- Docker installed
- `netcat` (nc) for testing

#### Start the Server

```bash
cd example
docker compose up --build
```

This builds and runs the borkserver container with Docker Compose.

#### Test the Server

In another terminal, send a message to the borkserver:

```bash
# Using netcat (nc)
echo "hello" | nc 127.0.0.1 80
```

You should see: `hello, bork, bork, bork`

#### Health Status

5 seconds after starting, you can verify the health status of the container using `docker ps`. You should see the container status as `healthy`. An example output is shown below.

```
CONTAINER ID   IMAGE               COMMAND            CREATED         STATUS                   PORTS                                 NAMES
eaa56a103b9a   borkserver:latest   "python main.py"   5 seconds ago   Up 5 seconds (healthy)   0.0.0.0:80->80/tcp, [::]:80->80/tcp   borkserver
```

**Note**: The container is able to perform this health check because the Dockerfile includes `RUN apk add --no-cache netcat-openbsd`, which installs `netcat` so the container can test its own health endpoint.

#### Graceful Shutdown

Stop the server with Ctrl+C:

```bash
# Press Ctrl+C in the docker-compose terminal
# The container will shut down gracefully
```

The server should stop with no delay and show the following output:

```
Gracefully Stopping... press Ctrl+C again to force
Container borkserver Stopping
Container borkserver Stopped
borkserver exited with code 0
```

## License

This project is licensed under the MIT License - see the [LICENSE.txt](LICENSE.txt) file for details.

## AI Attribution

This README was written with the assistance of AI (Claude Haiku 4.5).
