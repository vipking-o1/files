import http.server
import socketserver
import os
import urllib.request
import socket
import miniupnpc

# ---------- SETTINGS ----------
PORT = 8080  # Use a safe port
FOLDER = os.path.dirname(os.path.abspath(__file__))  # Serve the script's folder
# ------------------------------

# Change directory to the script's folder
os.chdir(FOLDER)

# Custom handler to log client IPs
class LoggingHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        client_ip = self.client_address[0]
        print(f"📥 Connection from {client_ip} - {format % args}")

# Start HTTP server
Handler = LoggingHTTPRequestHandler
httpd = socketserver.TCPServer(("", PORT), Handler)

# Get local IP
local_ip = socket.gethostbyname(socket.gethostname())

# Get external IP
try:
    external_ip = urllib.request.urlopen("https://api.ipify.org").read().decode("utf-8")
except Exception:
    external_ip = "Could not determine"

# Try to set up UPnP port forwarding
print("🔄 Setting up UPnP...")
u = miniupnpc.UPnP()
u.discoverdelay = 200
try:
    u.discover()
    u.selectigd()
    u.addportmapping(PORT, 'TCP', local_ip, PORT, 'Python File Share', '')
    print(f"✅ UPnP port {PORT} forwarded successfully")
except Exception as e:
    print(f"⚠️ UPnP setup failed: {e}")

print(f"🌐 Serving folder: {FOLDER}")
print(f"📂 Local access:  http://{local_ip}:{PORT}/")
print(f"🌍 External link: http://{external_ip}:{PORT}/")

try:
    httpd.serve_forever()
except KeyboardInterrupt:
    print("\n🛑 Shutting down server...")
    httpd.shutdown()
    try:
        u.deleteportmapping(PORT, 'TCP')
        print(f"🧹 Port {PORT} unmapped from UPnP")
    except Exception:
        pass
