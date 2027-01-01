import json, unicodedata
from difflib import SequenceMatcher
from urllib.request import Request, urlopen
import pandas as pd
import streamlit as st
import estilo
from directo import ligas

alias = {"ath madrid": "atletico madrid", "ath bilbao": "athletic club", "vallecano": "rayo vallecano",
         "sociedad": "real sociedad", "espanol": "espanyol", "betis": "real betis", "celta": "celta vigo",
         "man united": "manchester united", "man city": "manchester city", "nott'm forest": "nottingham forest",
         "wolves": "wolverhampton wanderers", "qpr": "queens park rangers", "sheffield weds": "sheffield wednesday",
         "ein frankfurt": "eintracht frankfurt", "m'gladbach": "borussia monchengladbach", "paris sg": "paris saint germain",
         "inter": "internazionale", "sp gijon": "sporting gijon", "la coruna": "deportivo la coruna",
         "santander": "racing santander", "sp lisbon": "sporting cp"}

def limpio(nombre):
    s = unicodedata.normalize("NFKD", str(nombre).lower())
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("-", " ").replace(".", "")
    return " ".join(p for p in s.split() if p not in ("fc", "cf", "cd", "ud", "rcd", "ca", "afc", "sc", "ac", "as", "ssc", "rc"))

@st.cache_data(ttl=86400)
def lista_escudos(slug):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/teams"
    datos = json.load(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10))
    logos = {}
    for x in datos["sports"][0]["leagues"][0]["teams"]:
        t = x["team"]
        if t.get("logos"):
            for campo in ("displayName", "shortDisplayName", "location"):
                if t.get(campo):
                    logos.setdefault(limpio(t[campo]), t["logos"][0]["href"])
    return logos

def buscar(equipo, logos):
    n = limpio(alias.get(limpio(equipo), equipo))
    if n in logos:
        return logos[n]
    parecidos = {url for k, url in logos.items() if n in k or k in n}
    if len(parecidos) == 1:
        return parecidos.pop()
    mejor = max(logos, key=lambda k: SequenceMatcher(None, n, k).ratio(), default=None)
    return logos[mejor] if mejor and SequenceMatcher(None, n, mejor).ratio() >= 0.8 else None

def escudos(cod):
    if not hasattr(estilo, "_original"):
        estilo._original = estilo.escudo
    try:
        logos = lista_escudos(ligas[cod][1])
    except Exception:
        return

    def nuevo(equipo):
        url = buscar(equipo, logos)
        return f'<img src="{url}" width="36" style="vertical-align:middle;margin:0 6px">' if url else estilo._original(equipo)

    estilo.escudo = nuevo

@st.cache_data(ttl=86400)
def historico(web, cod):
    partes = []
    for t in ["2122", "2223", "2324", "2425", "2526", "2627"]:
        try:
            partes.append(pd.read_csv(f"{web}mmz4281/{t}/{cod}.csv", encoding="latin-1", on_bad_lines="skip"))
        except Exception:
            pass
    return pd.concat(partes).dropna(subset=["FTHG", "FTAG"])

def cara_a_cara(web, cod, a, b):
    st.subheader("⚔️ Cara a cara")
    try:
        d = historico(web, cod)
    except Exception:
        st.caption("No se han podido cargar los enfrentamientos.")
        return
    d = d[((d["HomeTeam"] == a) & (d["AwayTeam"] == b)) | ((d["HomeTeam"] == b) & (d["AwayTeam"] == a))]
    if d.empty:
        st.caption("No hay enfrentamientos de liga recientes.")
        return
    d = d.assign(F=pd.to_datetime(d["Date"], dayfirst=True, format="mixed")).sort_values("F", ascending=False).head(6)
    ga = sum((p.HomeTeam == a and p.FTHG > p.FTAG) or (p.AwayTeam == a and p.FTAG > p.FTHG) for p in d.itertuples())
    empates = int((d["FTHG"] == d["FTAG"]).sum())
    st.write(f"**{a}** {ga} victorias · {empates} empates · {len(d) - ga - empates} victorias **{b}**")
    st.dataframe(pd.DataFrame([{"Fecha": p.F.strftime("%d/%m/%Y"), "Local": p.HomeTeam,
                                "Marcador": f"{int(p.FTHG)}-{int(p.FTAG)}", "Visitante": p.AwayTeam} for p in d.itertuples()]), hide_index=True)
