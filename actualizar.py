
import requests
import json
import unicodedata
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

URL_PRUEBA = (
    "https://resultadosbalonmano.isquad.es/"
    "competicion_movil.php?id=1034302&seleccion=1"
)

def normalizar(texto):
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    ).upper()

def consultar(url):
    print("Consultando fuente oficial:", url)

    respuesta = requests.get(
        url,
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=30
    )

    respuesta.raise_for_status()

    soup = BeautifulSoup(
        respuesta.content,
        "html.parser"
    )

    tablas = []

    for tabla in soup.find_all("table"):
        filas = []

        for fila in tabla.find_all("tr"):
            celdas = [
                celda.get_text(" ", strip=True)
                for celda in fila.find_all(["th", "td"])
            ]

            if celdas:
                filas.append(celdas)

        if filas:
            tablas.append(filas)

    return tablas

def main():
    tablas = consultar(URL_PRUEBA)

    print("Tablas encontradas:", len(tablas))

    if not tablas:
        raise RuntimeError(
            "No se encontraron tablas en la fuente"
        )

    coincidencias = []

    for numero, tabla in enumerate(tablas, 1):
        for fila in tabla:
            texto = normalizar(" ".join(fila))

            if "ARAGON" in texto:
                coincidencias.append({
                    "tabla": numero,
                    "datos": fila
                })
                print(fila)

    informe = {
        "modo": "PRUEBA HISTORICA 2026",
        "fuente": URL_PRUEBA,
        "consulta": datetime.now().astimezone().isoformat(),
        "tablas_encontradas": len(tablas),
        "coincidencias_aragon": coincidencias,
        "tablas": tablas
    }

    destino = BASE / "prueba_isquad.json"

    destino.write_text(
        json.dumps(
            informe,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("Informe generado:", destino.name)

    if not coincidencias:
        raise RuntimeError(
            "No se encontraron filas de Aragon"
        )

    print("PRUEBA COMPLETADA")

if __name__ == "__main__":
    main()
