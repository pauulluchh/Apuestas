import pandas as pd
import streamlit as st

def ver(datos):
    st.subheader("Rachas")
    d = datos.assign(F=pd.to_datetime(datos["Date"], dayfirst=True)).sort_values("F")
    equipos = sorted(set(d[d["F"] >= "2026-07-01"]["HomeTeam"]))
    eq = st.selectbox("Equipo", equipos, key="racha")
    periodo = st.radio("Periodo", ["Últimos 5", "Últimos 10", "Temporada"], horizontal=True)
    donde = st.radio("Partidos", ["Todos", "Solo local", "Solo visitante"], horizontal=True)

    if donde == "Solo local":
        d = d[d["HomeTeam"] == eq]
    elif donde == "Solo visitante":
        d = d[d["AwayTeam"] == eq]
    else:
        d = d[(d["HomeTeam"] == eq) | (d["AwayTeam"] == eq)]
    if periodo == "Temporada":
        d = d[d["F"] >= "2026-07-01"]
    else:
        d = d.tail(5 if periodo == "Últimos 5" else 10)
    if d.empty:
        st.info("No hay partidos con ese filtro.")
        return

    filas = []
    for _, p in d.iterrows():
        casa = p["HomeTeam"] == eq
        x, y = ("H", "A") if casa else ("A", "H")
        gf, gc = int(p["FT" + x + "G"]), int(p["FT" + y + "G"])
        marca = "✅" if gf > gc else "➖" if gf == gc else "❌"
        filas.append({"Fecha": p["Date"], "Rival": p["AwayTeam"] if casa else p["HomeTeam"],
                      "Resultado": f"{marca} {int(p['FTHG'])}-{int(p['FTAG'])}",
                      "Córners": p[x + "C"], "Tiros a puerta": p[x + "ST"],
                      "Tiros no a puerta": p[x + "S"] - p[x + "ST"], "Amarillas": p[x + "Y"]})
    t = pd.DataFrame(filas)
    st.dataframe(t, hide_index=True)

    tarjetas = [("🚩", "Córners", 6, "#22c55e"), ("🎯", "Tiros a puerta", 4, "#38bdf8"),
                ("💨", "Tiros no a puerta", 6, "#c084fc"), ("🟨", "Amarillas", 2, "#facc15")]
    html = '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">'
    for icono, col, linea, color in tarjetas:
        veces = int((t[col] > linea).sum())
        ancho = 100 * veces / len(t)
        html += (f'<div style="background:#16233a;border-top:5px solid {color};border-radius:12px;padding:12px;text-align:center;color:white">'
                 f'<div>{icono} {col}</div>'
                 f'<div style="font-size:34px;font-weight:bold;color:{color}">{t[col].mean():.1f}</div>'
                 f'<div style="font-size:12px">de media</div>'
                 f'<div style="background:#334155;border-radius:6px;height:8px;margin:8px 0">'
                 f'<div style="background:{color};width:{ancho}%;height:8px;border-radius:6px"></div></div>'
                 f'<div style="font-size:13px">Más de {linea}: <b>{veces} de {len(t)}</b></div></div>')
    st.markdown(html + "</div>", unsafe_allow_html=True)
