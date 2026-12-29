import json, os, urllib.request
from datetime import datetime, timezone

LIGAS = {"PL": "Premier League", "PD": "La Liga", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1"}
salida = {"actualizado": datetime.now(timezone.utc).isoformat(), "ligas": []}

for codigo, nombre in LIGAS.items():
    url = f"https://api.football-data.org/v4/competitions/{codigo}/matches?status=FINISHED"
    pet = urllib.request.Request(url, headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
    with urllib.request.urlopen(pet, timeout=30) as r:
        partidos = json.load(r)["matches"]
    filas = [[p["utcDate"][:10], p["homeTeam"]["name"], p["awayTeam"]["name"],
              p["score"]["fullTime"]["home"], p["score"]["fullTime"]["away"]]
             for p in partidos if p["score"]["fullTime"]["home"] is not None]
    salida["ligas"].append({"nombre": nombre, "partidos": filas})

with open("datos.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False)
