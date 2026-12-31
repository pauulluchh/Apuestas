import pandas as pd
import streamlit as st

def ver(datos):
    st.subheader("Últimos 5 partidos")
    d = datos.assign(F=pd.to_datetime(datos["Date"], dayfirst=True)).sort_values("F")
    equipos = sorted(set(d[d["F"] >= "2026-07-01"]["HomeTeam"]))
    eq = st.selectbox("Equipo", equipos, key="racha")
    filas = []
    for _, p in d[(d["HomeTeam"] == eq) | (d["AwayTeam"] == eq)].tail(5).iterrows():
        casa = p["HomeTeam"] == eq
        x, y = ("H", "A") if casa else ("A", "H")
        filas.append({"Fecha": p["Date"], "Rival": p["AwayTeam"] if casa else p["HomeTeam"],
                      "Córners": p[x + "C"], "Tiros a puerta": p[x + "ST"],
                      "Tiros no a puerta": p[x + "S"] - p[x + "ST"], "Amarillas": p[x + "Y"]})
    t = pd.DataFrame(filas)
    st.dataframe(t, hide_index=True)
    for col, linea in {"Córners": 6, "Tiros a puerta": 4, "Tiros no a puerta": 6, "Amarillas": 2}.items():
        veces = int((t[col] > linea).sum())
        st.write(f"**{col}**: media {t[col].mean():.1f}. Más de {linea} en {veces} de {len(t)} partidos.")
