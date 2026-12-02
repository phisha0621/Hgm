import os, json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEY = os.environ.get("1af5c02b08bbdd2481954014e818abaff195b0de265612c81f12bf4b2f92e833", "")
API = "http://apis.data.go.kr/B553077/api/open/sdsc2/storeListInRadius"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "shop-map-demo"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

class H(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/":
                self.send(200, open("index.html", "rb").read(), "text/html; charset=utf-8")
            elif u.path == "/api/geocode":
                url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
                    {"q": q["q"][0], "format": "json", "limit": 1, "accept-language": "ko"})
                self.send(200, json.dumps(get_json(url), ensure_ascii=False))
            elif u.path == "/api/stores":
                params = {"serviceKey": KEY, "pageNo": 1, "numOfRows": 1000,
                          "radius": q.get("r", ["500"])[0],
                          "cx": q["lon"][0], "cy": q["lat"][0], "type": "json"}
                data = get_json(API + "?" + urllib.parse.urlencode(params))
                items = data.get("body", {}).get("items", []) or []
                out = [{"name": i.get("bizesNm"), "cat": i.get("indsLclsNm"),
                        "lat": float(i["lat"]), "lon": float(i["lon"]),
                        "addr": i.get("rdnmAdr")} for i in items]
                self.send(200, json.dumps(out, ensure_ascii=False))
            else:
                self.send(404, "{}")
        except Exception as e:
            self.send(500, json.dumps({"error": str(e)}, ensure_ascii=False))

port = int(os.environ.get("PORT", 8080))
ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
