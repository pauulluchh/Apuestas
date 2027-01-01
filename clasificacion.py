import pandas as pd
import streamlit as st

def ver(datos):
    st.subheader("Clasificación")
    d = datos[pd.to_datetime(datos["Date"], dayfirst=True) >= "2026-07-01"]
    tabla = {}
    for _, p in d.iterrows():
        for eq, gf, gc in [(p["HomeTeam"], p["FTHG"], p["FTAG"]), (p["AwayTeam"], p["FTAG"], p["FTHG"])]:
            t = tabla.setdefault(eq, {"Equipo": eq, "PJ": 0, "G": 0, "E": 0, "P": 0, "GF": 0, "GC": 0, "DG": 0, "Pts": 0})
            t["PJ"] += 1
            t["G" if gf > gc else "E" if gf == gc else "P"] += 1
            t["GF"] += int(gf)
            t["GC"] += int(gc)
            t["DG"] += int(gf - gc)
            t["Pts"] += 3 if gf > gc else 1 if gf == gc else 0
    for eq, t in tabla.items():
        suyos = d[(d["HomeTeam"] == eq) | (d["AwayTeam"] == eq)]
        suyos = suyos.sort_values("Date", key=lambda s: pd.to_datetime(s, dayfirst=True)).tail(5)
        t["Forma"] = "".join("⚪" if p.FTHG == p.FTAG else "🟢" if (p.FTHG > p.FTAG) == (p.HomeTeam == eq) else "🔴" for p in suyos.itertuples())
    c = pd.DataFrame(tabla.values()).sort_values(["Pts", "DG", "GF"], ascending=False)
    c.insert(0, "Pos", range(1, len(c) + 1))
    st.dataframe(c, hide_index=True)
