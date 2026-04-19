import datetime

LOG_FILE = "app.log"


def log_event(event_type, message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{event_type}] {message}\n"

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)