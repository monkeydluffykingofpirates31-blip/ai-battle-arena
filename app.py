"""Run AI Battle Arena locally:  python3 app.py  ->  http://localhost:8000

Serves index.html (the whole app). API keys stay in the browser on
the user's device and go only to the AI provider - this server
never sees them.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)


if __name__ == "__main__":
    print("AI Battle Arena: http://localhost:8000  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
