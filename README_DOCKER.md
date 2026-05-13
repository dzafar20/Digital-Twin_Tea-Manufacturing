# Docker Setup — Industry 4.0 Carbon Digital Twin

## Quick Start

```bash
# Navigate to docker folder
cd docker

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f basyx
```

## Services

| Service         | Port | URL                        |
|-----------------|------|----------------------------|
| BaSyx AAS Server| 8081 | http://localhost:8081      |
| BaSyx Registry  | 8082 | http://localhost:8082      |
| PostgreSQL      | 5432 | localhost:5432             |
| Dashboard       | 3000 | http://localhost:3000      |

## After Docker starts

```bash
# Run the Python pipeline
cd ..
python main.py

# Verify AAS uploaded
curl http://localhost:8081/shells
curl http://localhost:8081/submodels
```

## Stop services

```bash
docker-compose down           # stop (keep data)
docker-compose down -v        # stop + delete data
```
