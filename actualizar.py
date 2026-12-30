import json, os, time, urllib.request
from datetime import datetime, timezone

LIGAS = {"PL": "Premier League", "PD": "La Liga", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1"}
salida = {"actualizado": datetime.now(timezone.utc).isoformat(), "ligas": []}

def pedir(ruta):
    time.sleep(7)  # el plan gratuito admite pocas consultas por minuto
    pet = urllib.request.Request("https://api.football-data.org/v4/competitions/" + ruta,
                                 headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
    with urllib.request.urlopen(pet, timeout=30) as r:
        return json.load(r)

for codigo, nombre in LIGAS.items():
    partidos = pedir(f"{codigo}/matches?status=FINISHED")["matches"]
    general = next(s for s in pedir(f"{codigo}/standings")["standings"] if s["type"] == "TOTAL")
    tabla = [[e["position"], e["team"]["name"], e["playedGames"], e["won"], e["draw"], e["lost"],
              e["goalsFor"], e["goalsAgainst"], e["goalDifference"], e["points"]] for e in general["table"]]
    filas = [[p["utcDate"][:10], p["homeTeam"]["name"], p["awayTeam"]["name"],
              p["score"]["fullTime"]["home"], p["score"]["fullTime"]["away"]]
             for p in partidos if p["score"]["fullTime"]["home"] is not None]
    salida["ligas"].append({"nombre": nombre, "partidos": filas, "tabla": tabla,
                            "escudos": {e["team"]["name"]: e["team"].get("crest") for e in general["table"]}})

with open("datos.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False)
