# Structured Logging Guide - AI News Portal

## Quick Start

### View Logs
```bash
# Follow live logs
docker logs ai-news-backend --follow

# View last 100 lines
docker logs ai-news-backend --tail 100

# Search for specific agent
docker logs ai-news-backend | grep '"agent":"InsightCrew"'

# Search by log level
docker logs ai-news-backend | grep '"level":"ERROR"'

# Find all article events
docker logs ai-news-backend | grep "article_id"
```

### Change Log Level
Edit `docker-compose.yml`:
```yaml
environment:
  - LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

Then restart:
```bash
docker-compose up -d backend
```

## JSON Log Structure

Each log line is a JSON object:
```json
{
  "timestamp": "2025-11-29T04:00:00.123Z",
  "level": "INFO",
  "logger": "ai_news_portal",
  "message": "Agent InsightCrew: Starting research task",
  "module": "main",
  "function": "run_insight_agent",
  "line": 921,
  "agent": "InsightCrew",
  "article_id": 123
}
```

## Using with Log Aggregators

### Option 1: Dozzle (Web UI - Easiest)
```bash
docker run -d --name dozzle -p 8888:8080 -v /var/run/docker.sock:/var/run/docker.sock amir20/dozzle
```
Open: http://localhost:8888

### Option 2: Grafana Loki (Already in docker-compose.yml)
- Grafana UI: http://localhost:3001 (admin/admin)
- Logs automatically collected by Promtail
- Query with LogQL: `{container_name="ai-news-backend"} |= "agent"`

### Option 3: Export to File
```bash
# Export all logs to file
docker logs ai-news-backend > backend_logs.jsonl 2>&1

# Export only errors
docker logs ai-news-backend 2>&1 | grep '"level":"ERROR"' > errors.jsonl
```

## Common Search Patterns

### By Agent
```bash
# All InsightCrew logs
docker logs ai-news-backend | grep '"agent":"InsightCrew"'

# All agent actions
docker logs ai-news-backend | grep '"agent":'
```

### By Article
```bash
# Specific article
docker logs ai-news-backend | grep '"article_id":123'

# All article events
docker logs ai-news-backend | grep "article_id"
```

### By Error
```bash
# All errors
docker logs ai-news-backend | grep '"level":"ERROR"'

# Errors with stack traces
docker logs ai-news-backend | grep -A 10 '"exception":'
```

### By Time Range
```bash
# Last hour (requires jq)
docker logs ai-news-backend --since 1h

# Specific date
docker logs ai-news-backend --since "2025-11-29T00:00:00"
```

## Log Levels

- **DEBUG**: Detailed diagnostic info (agent steps, API calls)
- **INFO**: General informational messages (default)
- **WARNING**: Warning messages (recoverable issues)
- **ERROR**: Error messages (failures)
- **CRITICAL**: Critical failures (system down)

## Tips

1. **Production**: Use `LOG_LEVEL=INFO`
2. **Debugging**: Use `LOG_LEVEL=DEBUG`
3. **Performance**: Lower log levels = better performance
4. **Storage**: JSON logs are larger but more searchable
5. **Grafana**: Already configured in docker-compose.yml for advanced querying
