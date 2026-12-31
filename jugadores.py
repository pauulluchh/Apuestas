import json, re
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import pandas as pd
import streamlit as st

ligas = {"SP1": "soccer_la_liga", "E0": "soccer_epl"}
mercados = {"anytime_goal_scorer": "Goleador", "player_shots_on_target": "Tiros a puerta", "player_shots": "Tiros"}

@st.cache_data(ttl=1800)
def pedir(ruta):
    url = "https://api.prop-line.com/v1/sports/" + ruta
    url += ("&" if "?" in url else "?") + "apiKey=" + st.secrets["PROPLINE_KEY"]
    return json.load(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))

def ver(cod):
    st.subheader("👟 Jugadores")
    if cod not in ligas:
        st.info("De momento solo en LaLiga y Premier League.")
        return
    try:
        ahora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        eventos = sorted([e for e in pedir(ligas[cod] + "/events") if e["commence_time"] > ahora], key=lambda e: e["commence_time"])[:5]
        if not eventos:
            st.info("No hay partidos con datos de jugadores.")
            return
        nombres = {f"{e['home_team']} - {e['away_team']}": e["id"] for e in eventos}
        partido = st.selectbox("Partido (jugadores)", list(nombres), key="jug" + cod)
        datos = pedir(f"{ligas[cod]}/events/{nombres[partido]}/odds?markets=" + ",".join(mercados))
        mejores = {}
        for casa in datos.get("bookmakers", []):
            for m in casa.get("markets", []):
                if m["key"] not in mercados:
                    continue
                for o in m.get("outcomes", []):
                    n, precio, punto = o.get("name", ""), o.get("price"), o.get("point")
                    if n in ("Under", "No") or not precio:
                        continue
                    jugador = o.get("description") or m.get("description") or n
                    jugador = re.sub(r"( Shots on Target| Shots| \([A-Z]+\))$", "", jugador)
                    mas = re.match(r"(\d+)\+", n)
                    if m["key"] == "anytime_goal_scorer":
                        if punto and punto > 0.5:
                            continue
                        apuesta = "Marca"
                    elif mas:
                        apuesta = f"{mas.group(1)} o más"
                    elif punto is not None:
                        apuesta = f"Más de {punto}"
                    else:
                        continue
                    cuota = 1 + (precio / 100 if precio > 0 else 100 / -precio)
                    clave = (mercados[m["key"]], jugador, apuesta)
                    if clave not in mejores or cuota > mejores[clave][0]:
                        mejores[clave] = (cuota, casa["title"])
        if not mejores:
            st.info("Aún no hay cuotas de jugadores para este partido.")
            return
        t = pd.DataFrame([{"Mercado": k[0], "Jugador": k[1], "Apuesta": k[2], "Cuota": round(c, 2), "Prob. según cuota %": round(100 / c), "Casa": casa} for k, (c, casa) in mejores.items()])
        for nombre in mercados.values():
            parte = unir(t[t["Mercado"] == nombre]).drop(columns="Mercado").sort_values("Cuota")
            if not parte.empty:
                st.markdown(f"**{nombre}**")
                st.dataframe(parte, hide_index=True)
    except Exception as error:
        st.warning(f"No se han podido cargar los jugadores: {error}")
def unir(df):
    import unicodedata
    from difflib import SequenceMatcher

    def clave(nombre):
        s = unicodedata.normalize("NFKD", nombre.lower())
        s = "".join(c for c in s if not unicodedata.combining(c))
        return " ".join(sorted(s.replace("-", "").replace(".", "").split()))

    vistos, cambios = {}, {}
    for nombre in sorted(df["Jugador"].unique(), key=lambda n: (len(n.split()), len(n)), reverse=True):
        k = clave(nombre)
        iguales = [v for v in vistos if v == k or SequenceMatcher(None, v, k).ratio() >= 0.9]
        if not iguales and " " not in k:
            iguales = [v for v in vistos if k in v.split()]
        if len(iguales) == 1 or k in iguales:
            cambios[nombre] = vistos[k if k in iguales else iguales[0]]
        else:
            vistos[k] = cambios[nombre] = nombre
    df = df.assign(Jugador=df["Jugador"].map(cambios))
    return df.sort_values("Cuota", ascending=False).drop_duplicates(["Jugador", "Apuesta"])
