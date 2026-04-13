"""
Structured logging configuration for AI News Portal Backend
Enables JSON-formatted logs for easy searching in log aggregators
"""
import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict

class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    Makes logs searchable in tools like Loki, ELK, Dozzle, etc.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_data: Dict[str, Any] = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, 'agent'):
            log_data['agent'] = record.agent
        if hasattr(record, 'article_id'):
            log_data['article_id'] = record.article_id
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id
            
        return json.dumps(log_data, ensure_ascii=False)


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Setup structured JSON logging for the application
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    # Create root logger
    logger = logging.getLogger("ai_news_portal")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Create console handler with JSON formatter
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(JSONFormatter())
    logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


# Convenience functions for structured logging
def log_agent_action(logger: logging.Logger, agent_name: str, action: str, **kwargs):
    """Log agent-specific actions"""
    logger.info(
        f"Agent {agent_name}: {action}",
        extra={'agent': agent_name, **kwargs}
    )


def log_article_event(logger: logging.Logger, article_id: int, event: str, **kwargs):
    """Log article-related events"""
    logger.info(
        f"Article {article_id}: {event}",
        extra={'article_id': article_id, **kwargs}
    )


def log_api_request(logger: logging.Logger, method: str, path: str, **kwargs):
    """Log API requests"""
    logger.info(
        f"{method} {path}",
        extra={'method': method, 'path': path, **kwargs}
    )


# Example usage:
if __name__ == "__main__":
    logger = setup_logging("DEBUG")
    
    # Standard log
    logger.info("Backend started successfully")
    
    # Agent log
    log_agent_action(logger, "InsightCrew", "Starting research task", topic="AI Trends")
    
    # Article log
    log_article_event(logger, 123, "Quality control passed", qc_score=0.95)
    
    # API log
    log_api_request(logger, "GET", "/articles", status_code=200, response_time_ms=45)
    
    # Error log
    try:
        raise ValueError("Example error")
    except Exception as e:
        logger.error("Error occurred", exc_info=True, extra={'agent': 'TestAgent'})
