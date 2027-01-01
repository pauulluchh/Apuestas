import json
from urllib.request import Request, urlopen
import pandas as pd
import streamlit as st
from combinada import extras

archivo = "historial_apuestas.json"

def api(ruta, datos=None, metodo="GET"):
    req = Request("https://api.github.com/gists" + ruta, method=metodo,
                  data=json.dumps(datos).encode() if datos else None,
                  headers={"Authorization": "Bearer " + st.secrets["GITHUB_TOKEN"], "User-Agent": "apuestas",
                           "Accept": "application/vnd.github+json"})
    return json.load(urlopen(req, timeout=15))

def leer():
    for g in api("?per_page=100"):
        if archivo in g["files"]:
            return g["id"], json.loads(api("/" + g["id"])["files"][archivo]["content"])
    nuevo = api("", {"public": False, "files": {archivo: {"content": "[]"}}}, "POST")
    return nuevo["id"], []

def acerto(h, p):
    a, b, ap = h["local"], h["visitante"], h["apuesta"]
    gl, gv = p["FTHG"], p["FTAG"]
    simples = {"Gana " + a: gl > gv, "Gana " + b: gl < gv, "Empate": gl == gv,
               a + " o empate": gl >= gv, b + " o empate": gl <= gv,
               "Más de 2.5 goles": gl + gv > 2.5, "Menos de 2.5 goles": gl + gv < 2.5}
    if ap in simples:
        return bool(simples[ap])
    tipo, resto = ap.split(": ")
    x, y = {"Goles": ("FTHG", "FTAG"), "Córners": ("HC", "AC"), "Tiros a puerta": ("HST", "AST"), "Amarillas": ("HY", "AY")}[tipo]
    total, linea = p[x] + p[y], float(resto.split()[-1])
    if pd.isna(total):
        return None
    return bool(total > linea if resto.startswith("más") else total < linea)

@st.cache_data(ttl=600)
def sincronizar(cod, _datos, web, _calcular, _cuotas_de, _previsto, _poisson):
    gid, hist = leer()
    antes = json.dumps(hist)

    fechas = pd.to_datetime(_datos["Date"], dayfirst=True)
    for h in hist:
        if h["liga"] != cod or h["res"] is not None:
            continue
        cerca = (fechas - pd.Timestamp(h["fecha"])).abs() <= pd.Timedelta(days=2)
        fila = _datos[(_datos["HomeTeam"] == h["local"]) & (_datos["AwayTeam"] == h["visitante"]) & cerca]
        if not fila.empty:
            h["res"] = acerto(h, fila.iloc[0])

    fx = pd.read_csv(web + "fixtures.csv", encoding="utf-8-sig")
    fx = fx[fx["Div"] == cod].copy()
    cuando = pd.to_datetime(fx["Date"] + " " + fx["Time"], dayfirst=True).dt.tz_localize("Europe/London")
    fx = fx[cuando > pd.Timestamp.now(tz="Europe/London")]
    vistas = {(h["fecha"], h["local"], h["visitante"], h["apuesta"]) for h in hist}
    for _, f in fx.iterrows():
        a, b = f["HomeTeam"], f["AwayTeam"]
        probs = _calcular(a, b)
        if probs is None:
            continue
        cuotas = _cuotas_de(f, a, b)
        nuevas = [(k, p, float(cuotas[k])) for k, p in probs.items()
                  if pd.notna(cuotas[k]) and p >= 0.45 and p * cuotas[k] > 1]
        nuevas += [(m["Apuesta"], m["Probabilidad %"] / 100, None) for m in extras(_previsto, _poisson, {0: f})]
        fecha = pd.to_datetime(f["Date"], dayfirst=True).strftime("%Y-%m-%d")
        for k, p, c in nuevas:
            if (fecha, a, b, k) not in vistas:
                hist.append({"liga": cod, "fecha": fecha, "local": a, "visitante": b, "apuesta": k,
                             "prob": round(float(p) * 100), "cuota": round(c, 2) if c else None, "res": None})

    if json.dumps(hist) != antes:
        api("/" + gid, {"files": {archivo: {"content": json.dumps(hist)}}}, "PATCH")
    return hist

def ver(cod, datos, web, calcular, cuotas_de, previsto, poisson):
    with st.expander("📒 Historial de aciertos"):
        try:
            hist = sincronizar(cod, datos, web, calcular, cuotas_de, previsto, poisson)
        except Exception as error:
            st.warning(f"No se ha podido cargar el historial: {error}")
            return
        hechas = [h for h in hist if h["res"] is not None]
        reales = [h for h in hechas if h["cuota"]]
        balance = sum(h["cuota"] - 1 if h["res"] else -1 for h in reales)
        if hechas:
            st.metric("Aciertos (desde el principio)", f"{sum(h['res'] for h in hechas) / len(hechas):.0%}", f"{len(hechas)} resueltas", delta_color="off")
        if reales:
            st.metric("Balance (1 € por apuesta)", f"{balance:+.2f} €")

        limite = (pd.Timestamp.now() - pd.Timedelta(days=7)).strftime("%Y-%m-%d")
        semana = sorted([h for h in hechas if h["liga"] == cod and h["fecha"] >= limite], key=lambda h: h["fecha"], reverse=True)
        st.markdown("**Última semana en esta liga**")
        if semana:
            st.dataframe(pd.DataFrame([{"Partido": f"{h['local']} - {h['visitante']}", "Apuesta": h["apuesta"],
                                        "¿Acertó?": "✅ Sí" if h["res"] else "❌ No"} for h in semana]), hide_index=True)
        else:
            st.caption("Todavía no hay resultados.")
        st.caption(f"Pendientes de resultado: {len(hist) - len(hechas)}")
