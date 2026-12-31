import json
from urllib.request import Request, urlopen
import pandas as pd
import streamlit as st

slugs = {"E0": "epl", "SP1": "la-liga", "I1": "serie-a", "D1": "bundesliga",
         "F1": "ligue-1", "N1": "eredivisie", "P1": "primeira-liga"}

def ver(cod):
    st.subheader("Siguiente partido")
    if cod not in slugs:
        st.info("No hay calendario para esta liga.")
        return
    try:
        url = f"https://fixturedownload.com/feed/json/{slugs[cod]}-2026"
        req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        cal = pd.DataFrame(json.load(urlopen(req, timeout=20)))
        cal["F"] = pd.to_datetime(cal["DateUtc"], utc=True).dt.tz_convert("Europe/Madrid")
        eq = st.selectbox("Equipo (calendario)", sorted(set(cal["HomeTeam"])), key="cal" + cod)
        cal = cal[((cal["HomeTeam"] == eq) | (cal["AwayTeam"] == eq)) & (cal["F"] > pd.Timestamp.now(tz="Europe/Madrid"))].sort_values("F")
        if cal.empty:
            st.info("No he encontrado el siguiente partido.")
            return
        s = cal.iloc[0]
        dia = s["F"].weekday()
        recogida = s["F"] - pd.Timedelta(days=(dia - (4 if dia in (4, 5, 6, 0) else 1)) % 7)
        st.info(f"{s['HomeTeam']} - {s['AwayTeam']}, el {s['F']:%d/%m a las %H:%M}. Mira las cuotas a partir del {recogida:%d/%m} sobre las 19:00.")
    except Exception as error:
        st.warning(f"No se ha podido cargar el calendario: {error}")
