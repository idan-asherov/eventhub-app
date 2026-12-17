import os

REQUIRED = ["MONGO_URI", "MONGO_DB"]


def load_config():
    missing = [k for k in REQUIRED if not os.environ.get(k)]
    if missing:
        raise RuntimeError("Missing required environment variables: " + ", ".join(missing))
    return {k: os.environ[k] for k in REQUIRED}
