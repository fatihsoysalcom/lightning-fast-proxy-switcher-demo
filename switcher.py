import http.server
import socketserver
import threading
import time
import urllib.request

# Simulated Xray backend nodes mimicking rapid switching
SERVERS = {
    "Node-Istanbul-1": 8081,
    "Node-Frankfurt-2": 8082,
    "Node-Amsterdam-3": 8083
}

active_node = "Node-Istanbul-1"
switch_count = 0

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        global active_node
        start_time = time.perf_counter()
        
        # Simulate sub-15ms server routing switch logic
        if self.path == "/switch":
            nodes = list(SERVERS.keys())
            current_idx = nodes.index(active_node)
            active_node = nodes[(current_idx + 1) % len(nodes)]
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            msg = f"Switched to {active_node} in {elapsed_ms:.2f}ms\n"
            self.wfile.write(msg.encode('utf-8'))
            return

        # Standard proxy routing simulation
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        response = f"Active Route: {active_node} | Routing Latency: {elapsed_ms:.2f}ms\n"
        self.wfile.write(response.encode('utf-8'))

    def log_message(self, format, *args):
        # Suppress default noisy logs for clean demo output
        return

def run_server(port):
    with socketserver.TCPServer(("127.0.0.1", port), ProxyHandler) as httpd:
        httpd.serve_forever()

if __name__ == "__main__":
    PORT = 8080
    server_thread = threading.Thread(target=run_server, args=(PORT,), daemon=True)
    server_thread.start()
    
    print(f"[*] Fast Xray Client Mock running on http://127.0.0.1:{PORT}")
    print("[*] Testing instantaneous server switching performance...")
    
    time.sleep(0.5)
    
    # Benchmark local routing and switching speed
    for i in range(3):
        req_start = time.perf_counter()
        req = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/switch")
        resp_data = req.read().decode('utf-8').strip()
        total_ms = (time.perf_counter() - req_start) * 1000
        print(f"-> Test {i+1}: {resp_data} (Total roundtrip: {total_ms:.2f}ms)")
        time.sleep(0.2)
