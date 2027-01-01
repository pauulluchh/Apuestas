import json
from datetime import datetime
from html import escape
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
import streamlit as st

ligas = {"SP1": ("LaLiga", "esp.1"), "SP2": ("Segunda", "esp.2"), "E0": ("Premier League", "eng.1"),
         "E1": ("Championship", "eng.2"), "I1": ("Serie A", "ita.1"), "I2": ("Serie B", "ita.2"),
         "D1": ("Bundesliga", "ger.1"), "F1": ("Ligue 1", "fra.1"), "P1": ("Portugal", "por.1"),
         "N1": ("Holanda", "ned.1"), "B1": ("Bélgica", "bel.1"), "T1": ("Turquía", "tur.1"),
         "G1": ("Grecia", "gre.1"), "SC0": ("Escocia", "sco.1")}

@st.cache_data(ttl=30)
def pedir(slug, fecha):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard?dates={fecha}"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urlopen(req, timeout=10)).get("events", [])

def sucesos(comp, id_local):
    lista = []
    for d in comp.get("details", []):
        gol, roja = d.get("scoringPlay"), d.get("redCard")
        if d.get("shootout") or not (gol or roja):
            continue
        jugadores = d.get("athletesInvolved") or [{}]
        nombre = jugadores[0].get("displayName", "")
        if gol:
            icono = "⚽"
            nombre += " (p.p.)" if d.get("ownGoal") else " (penalti)" if d.get("penaltyKick") else ""
        else:
            icono = "🟥"
        es_local = d.get("team", {}).get("id") == id_local
        lista.append((d.get("clock", {}).get("displayValue", ""), icono, nombre, es_local))
    return lista

def partidos(slug):
    fecha = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d")
    lista = []
    for e in pedir(slug, fecha):
        comp = e["competitions"][0]
        local = next(x for x in comp["competitors"] if x["homeAway"] == "home")
        fuera = next(x for x in comp["competitors"] if x["homeAway"] == "away")
        estado = e["status"]["type"]["state"]
        if estado == "pre":
            hora = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Madrid"))
            marcador, minuto = "vs", f"{hora:%H:%M}"
        else:
            marcador = f"{local['score']} - {fuera['score']}"
            if estado == "post":
                minuto = "Final"
            elif e["status"]["type"].get("shortDetail") == "HT":
                minuto = "Descanso"
            else:
                minuto = "🔴 " + e["status"].get("displayClock", "")
        lista.append((estado, local["team"]["displayName"], marcador, fuera["team"]["displayName"], minuto,
                      sucesos(comp, local["team"]["id"])))
    return lista

def centro(texto):
    st.markdown(f'<div style="text-align:center;color:#ffd21f;margin:6px 0">── {texto} ──</div>', unsafe_allow_html=True)

def tarjeta(p):
    estado, a, marcador, b, minuto, eventos = p
    st.markdown(f'<div style="background:#16233a;border-radius:12px;padding:10px;margin-bottom:4px;text-align:center;color:white">'
                f'<small style="color:#ffd21f">{escape(minuto)}</small><br>'
                f'{escape(a)} <b style="font-size:24px;margin:0 10px">{marcador}</b> {escape(b)}</div>', unsafe_allow_html=True)
    if estado == "pre":
        return
    with st.expander(f"📋 Ver partido: {a} - {b}"):
        if estado == "post":
            centro(f"Final del partido {marcador}")
        for min_, icono, nombre, es_local in reversed(eventos):
            lado = "left" if es_local else "right"
            texto = f"<b>{escape(min_)}</b> {icono} {escape(nombre)}" if es_local else f"{escape(nombre)} {icono} <b>{escape(min_)}</b>"
            st.markdown(f'<div style="text-align:{lado};padding:4px 0">{texto}</div>', unsafe_allow_html=True)
        if not eventos:
            st.caption("Sin goles ni rojas.")
        centro("Inicio del partido")

@st.fragment(run_every=30)
def hoy(cod):
    st.subheader("Marcadores de hoy")
    try:
        lista = partidos(ligas[cod][1])
        if not lista:
            st.caption("Hoy no hay partidos de esta liga.")
        for p in lista:
            tarjeta(p)
    except Exception:
        st.warning("No se han podido cargar los marcadores.")

@st.fragment(run_every=30)
def live():
    st.subheader("🔴 En directo")
    hay, fallos = False, []
    for nombre, slug in ligas.values():
        try:
            jugando = [p for p in partidos(slug) if p[0] == "in"]
        except Exception:
            fallos.append(nombre)
            continue
        if jugando:
            hay = True
            st.markdown(f"**{nombre}**")
            for p in jugando:
                tarjeta(p)
    if not hay:
        st.info("Ahora mismo no hay partidos en juego.")
    if fallos:
        st.caption("No se ha podido consultar: " + ", ".join(fallos))
