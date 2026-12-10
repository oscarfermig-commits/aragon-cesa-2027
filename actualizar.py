import requests
import json
import hashlib
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

FUENTES = [
    "https://cesabalonmano.com/",
    "https://cesabalonmano.com/grupos/",
    "https://www.rfebm.com/el-cesa-2027-de-balonmano-ya-conoce-su-hoja-de-ruta/",
]

def consultar(url):
    informe = {"fuente": url}
    try:
        r = requests.get(url, timeout=(10, 25), headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.content, "html.parser")
        texto = soup.get_text(" ", strip=True)
        informe.update({"http": r.status_code, "url_final": r.url,
            "menciona_2027": "2027" in texto,
            "tablas": [[tr.get_text(" ", strip=True) for tr in t.find_all("tr")] for t in soup.find_all("table")],
            "enlaces": [{"texto": a.get_text(" ", strip=True), "href": a.get("href")} for a in soup.find_all("a", href=True)],
            "imagenes": [{"src": i.get("src"), "alt": i.get("alt")} for i in soup.find_all("img")],
            "sha256": hashlib.sha256(r.content).hexdigest(),
            "texto": texto[:30000]})
    except requests.RequestException as e:
        informe["error"] = str(e)
    print(url, informe.get("http", informe.get("error")))
    return informe

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        resultados = list(pool.map(consultar, FUENTES))
    Path("prueba_isquad.json").write_text(json.dumps({"modo": "DIAGNOSTICO FUENTES 2027", "consulta": datetime.now(timezone.utc).isoformat(), "fuentes": resultados}, ensure_ascii=False, indent=2), encoding="utf-8")
    if not any(r.get("http") == 200 and r.get("menciona_2027") for r in resultados):
        raise SystemExit("Ninguna fuente accesible con referencia a 2027")
