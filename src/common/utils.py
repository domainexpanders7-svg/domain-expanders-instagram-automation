import logging
import sys
from config.settings import settings

def setup_logger(name: str) -> logging.Logger:
    """Setup a standardized logger for modules and clients."""
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger is already configured
    if logger.handlers:
        return logger

    log_level_str = settings.system_log_level.upper()
    log_level = getattr(logging, log_level_str, logging.INFO)
    logger.setLevel(log_level)

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def clean_json_response(raw_text: str):
    """Extract and parse the first JSON object/array from raw LLM responses."""
    import json
    if not raw_text:
        raise ValueError("Empty response text")
    
    text = raw_text.strip()
    
    # Strip markdown wrapper if present
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
        
    first_brace = text.find("{")
    last_brace = text.rfind("}")
    
    if first_brace == -1 or last_brace == -1:
        first_bracket = text.find("[")
        last_bracket = text.rfind("]")
        if first_bracket != -1 and last_bracket != -1:
            return json.loads(text[first_bracket:last_bracket+1])
        # Return fallback parse attempt
        return json.loads(text)
        
    json_str = text[first_brace:last_brace+1]
    return json.loads(json_str)
