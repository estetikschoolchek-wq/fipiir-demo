"""Демо-бот Fipiir_store: отдаёт мини-приложение и отвечает кнопкой на сообщения."""
import json, os, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = os.environ["BOT_TOKEN"]                      # задаётся в настройках Render
URL = os.environ.get("RENDER_EXTERNAL_URL", "")      # Render подставляет сам
API = f"https://api.telegram.org/bot{TOKEN}/"
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "rb") as f:
    PAGE = f.read()


class Web(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        self.do_HEAD()
        self.wfile.write(PAGE)


def api(method, **data):
    req = urllib.request.Request(API + method, json.dumps(data).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=70) as r:
        return json.load(r)["result"]


def main():
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Web)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    offset = 0
    while True:
        try:
            for u in api("getUpdates", offset=offset, timeout=50):
                offset = u["update_id"] + 1
                msg = u.get("message")
                if not msg or msg["chat"]["type"] != "private":
                    continue
                try:
                    api("sendMessage", chat_id=msg["chat"]["id"],
                        text="Добро пожаловать в Fipiir_store 🤍\nЭто демо: каталог открывается по кнопке.",
                        reply_markup={"inline_keyboard": [[
                            {"text": "Открыть магазин", "web_app": {"url": URL}}]]})
                except Exception as e:
                    print("Не отправилось:", e, flush=True)
        except Exception as e:
            print("Ошибка связи с Telegram:", e, flush=True)
            time.sleep(5)


if __name__ == "__main__":
    main()
