# ============================================
# backend/maestro_emulator.py - AYNI KALDI
# ============================================
import socketserver
import json
import threading

class MaestroHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data = self.request.recv(4096).strip()
        text = data.decode(errors="ignore")
        print(f"[MAESTRO] Alınan ham veri: {text}")
        # JSON payload veya düz metin komutları kabul et
        try:
            obj = json.loads(text)
            print(f"[MAESTRO] Ayrıştırılan JSON planı kavşak {obj.get('kavsak_kodu', obj.get('intersection_id'))} için")
            resp = {"durum":"ok","mesaj":"plan kabul edildi"}
        except Exception:
            # basit metin kabulü
            resp = {"durum":"ok","mesaj":"metin kabul edildi", "yankı": text}
        resp_bytes = (json.dumps(resp) + "\n").encode()
        self.request.sendall(resp_bytes)

if __name__ == "__main__":
    HOST, PORT = "0.0.0.0", 5000
    server = socketserver.ThreadingTCPServer((HOST, PORT), MaestroHandler)
    print(f"[MAESTRO EMULATOR] {HOST}:{PORT} dinleniyor")
    server.serve_forever()