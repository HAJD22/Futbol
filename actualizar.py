import json, os, time, urllib.request
from datetime import datetime, timedelta, timezone

LIGAS = {"PL": "Premier League", "PD": "La Liga", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1",
         "DED": "Eredivisie", "PPL": "Primeira Liga", "ELC": "Championship", "BSA": "Brasileirão", "CL": "Champions League"}
salida = {"actualizado": datetime.now(timezone.utc).isoformat(), "ligas": []}

def pedir(ruta):
    time.sleep(7)  # el plan gratuito admite pocas consultas por minuto
    pet = urllib.request.Request("https://api.football-data.org/v4/competitions/" + ruta,
                                 headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
    with urllib.request.urlopen(pet, timeout=30) as r:
        return json.load(r)

def marcador(p):
    s = p["score"]  # en las copas, regularTime excluye prórroga y penales
    return s.get("regularTime") or s["fullTime"]

for codigo, nombre in LIGAS.items():
    try:
        todos = pedir(f"{codigo}/matches")["matches"]
        general = next(s for s in pedir(f"{codigo}/standings")["standings"] if s["type"] == "TOTAL")
    except Exception as error:  # si una liga falla, las demás siguen
        print(nombre, "no se pudo descargar:", error)
        continue
    filas = [[p["utcDate"][:10], p["homeTeam"]["name"], p["awayTeam"]["name"],
              marcador(p)["home"], marcador(p)["away"],
              (p["score"].get("halfTime") or {}).get("home"), (p["score"].get("halfTime") or {}).get("away")]
             for p in todos if p["status"] == "FINISHED" and marcador(p)["home"] is not None and p["homeTeam"]["name"]]
    proximos = sorted([p["utcDate"], p["homeTeam"]["name"], p["awayTeam"]["name"]]
                      for p in todos if p["status"] in ("SCHEDULED", "TIMED") and p["homeTeam"]["name"])[:40]
    tabla = [[e["position"], e["team"]["name"], e["playedGames"], e["won"], e["draw"], e["lost"],
              e["goalsFor"], e["goalsAgainst"], e["goalDifference"], e["points"]] for e in general["table"]]
    agenda = sorted(([p["utcDate"], p["homeTeam"]["name"], p["awayTeam"]["name"], marcador(p)["home"],
                      marcador(p)["away"], p["status"], p.get("matchday"), p.get("stage")]
                     for p in todos if p["homeTeam"]["name"] and p["awayTeam"]["name"]), key=lambda x: x[0])
    logo = (todos[0].get("competition") or {}).get("emblem") if todos else None
    salida["ligas"].append({"nombre": nombre, "partidos": filas, "proximos": proximos, "agenda": agenda, "logo": logo, "tabla": tabla,
                            "escudos": {e["team"]["name"]: e["team"].get("crest") for e in general["table"]}})

if not salida["ligas"]:
    raise SystemExit("No se pudo descargar ninguna liga")

with open("datos.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False)
