# parser.py
import dateparser
from datetime import datetime, timedelta

def parse_task(text, base_datetime=None):
    """
    Returns dict: { task: str, deadline: datetime, priority: 'low'|'medium'|'high' }
    """
    if base_datetime is None:
        base_datetime = datetime.now()

    # Try to parse any date/time phrase in the text
    dt = dateparser.parse(
        text,
        settings={
            'PREFER_DATES_FROM': 'future',
            'RELATIVE_BASE': base_datetime
        }
    )

    # fallback -> default to tomorrow 18:00
    if dt is None:
        dt = base_datetime + timedelta(days=1)
        dt = dt.replace(hour=18, minute=0, second=0, microsecond=0)

    lowered = text.lower()
    if any(k in lowered for k in ["urgent", "asap", "immediately", "now", "important", "deadline"]):
        pr = "high"
    elif any(k in lowered for k in ["tomorrow", "soon", "by", "today"]):
        pr = "medium"
    elif any(k in lowered for k in ["later", "whenever", "low"]):
        pr = "low"
    else:
        pr = "medium"

    return {"task": text.strip(), "deadline": dt, "priority": pr}
