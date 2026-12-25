import json
import os
from http.server import BaseHTTPRequestHandler
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers.get("content-length", 0))
        body = json.loads(self.rfile.read(size))
        log_text = body.get("log", "")

        try:
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a log analysis assistant. Summarize errors, root causes, and recommended fixes concisely."
                    },
                    {
                        "role": "user",
                        "content": log_text
                    }
                ],
                temperature=0.2,
            )

            analysis = completion.choices[0].message.content
            out = json.dumps({
                "lines": len(log_text.splitlines()),
                "analysis": analysis
            }).encode()
            status = 200

        except Exception as e:
            out = json.dumps({"error": str(e)}).encode()
            status = 500

        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(out)
