#!/bin/bash
# EC2 launch template user data (Amazon Linux 2023)
mkdir -p /opt/ticket
cat > /opt/ticket/app.py <<'PY'
import socket, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ForkingMixIn

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            end = time.process_time() + 0.1
            while time.process_time() < end:
                pass
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(("Ticket sale OK from " + socket.gethostname() + "\n").encode())
    def log_message(self, *a):
        pass

class S(ForkingMixIn, HTTPServer):
    max_children = 100
    request_queue_size = 256

S(("0.0.0.0", 80), H).serve_forever()
PY
cat > /etc/systemd/system/ticket.service <<'UNIT'
[Unit]
Description=Ticket demo app
After=network.target
[Service]
ExecStart=/usr/bin/python3 /opt/ticket/app.py
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now ticket
