import pandas as pd
import streamlit as st

def guardar(key, partido, filas):
    boleto = st.session_state.setdefault("boleto", {})
    for i, c in st.session_state[key]["edited_rows"].items():
        f = filas[int(i)]
        if c.get("✔") and c.get("Tu cuota"):
            boleto[partido] = (f["Apuesta"], c["Tu cuota"], f["Prob %"] / 100)
        elif boleto.get(partido, ("",))[0] == f["Apuesta"]:
            boleto.pop(partido)

def ver(previsto, poisson, a, b):
    st.subheader("➕ Más apuestas")
    tipo = st.selectbox("Estadística", ["Goles", "Córners", "Tiros a puerta", "Tiros no a puerta", "Amarillas"], key="mas")
    if tipo == "Tiros no a puerta":
        (l1, v1), (l2, v2) = previsto(a, b, "HS", "AS"), previsto(a, b, "HST", "AST")
        l, v = max(l1 - l2, 0), max(v1 - v2, 0)
    else:
        cols = {"Goles": ("FTHG", "FTAG"), "Córners": ("HC", "AC"), "Tiros a puerta": ("HST", "AST"), "Amarillas": ("HY", "AY")}
        l, v = previsto(a, b, *cols[tipo])
    total, equipo = {"Goles": ([0.5, 1.5, 2.5, 3.5, 4.5], [0.5, 1.5, 2.5]),
                     "Córners": ([7.5, 8.5, 9.5, 10.5, 11.5], [3.5, 4.5, 5.5, 6.5]),
                     "Tiros a puerta": ([6.5, 7.5, 8.5, 9.5], [2.5, 3.5, 4.5, 5.5]),
                     "Tiros no a puerta": ([12.5, 14.5, 16.5], [5.5, 7.5, 9.5]),
                     "Amarillas": ([2.5, 3.5, 4.5, 5.5], [1.5, 2.5, 3.5])}[tipo]
    filas = []
    for quien, m, lineas in [("Total", l + v, total), (a, l, equipo), (b, v, equipo)]:
        if pd.isna(m):
            continue
        for n in lineas:
            menos = sum(poisson(k, m) for k in range(int(n) + 1))
            for texto, p in [("más de", 1 - menos), ("menos de", menos)]:
                if 0.5 <= p <= 0.9:
                    filas.append({"Apuesta": f"{tipo} {quien}: {texto} {n}", "Prob %": round(p * 100), "Cuota mínima": round(1 / p, 2)})
    if not filas:
        st.info("No hay datos suficientes.")
        return
    filas.sort(key=lambda f: f["Prob %"], reverse=True)
    t = pd.DataFrame(filas)
    t.insert(0, "✔", False)
    t["Tu cuota"] = None
    key = f"mas {a} {b} {tipo}"
    st.data_editor(t, key=key, hide_index=True, disabled=["Apuesta", "Prob %", "Cuota mínima"],
                   column_config={"Tu cuota": st.column_config.NumberColumn(min_value=1.01, step=0.01)},
                   on_change=guardar, args=(key, f"{a} - {b}", filas))
    st.caption("Escribe tu cuota y marca ✔. Solo compensa, según el modelo, si supera la cuota mínima.")
def destacadas(previsto, poisson, partidos):
    st.subheader("🔥 Muy probables")
    filas = []
    for f in partidos.values():
        a, b = f["HomeTeam"], f["AwayTeam"]
        opciones = []
        for nombre, cols, lineas in [("Goles", ("FTHG", "FTAG"), [1.5, 2.5, 3.5]),
                                     ("Córners", ("HC", "AC"), [7.5, 8.5, 11.5]),
                                     ("Tiros a puerta", ("HST", "AST"), [6.5, 7.5, 9.5]),
                                     ("Amarillas", ("HY", "AY"), [2.5, 3.5, 5.5])]:
            m = sum(previsto(a, b, *cols))
            if pd.isna(m):
                continue
            for n in lineas:
                menos = sum(poisson(k, m) for k in range(int(n) + 1))
                for texto, p in [("más de", 1 - menos), ("menos de", menos)]:
                    if 0.8 <= p <= 0.9:
                        opciones.append((p, f"{nombre}: {texto} {n}"))
        for p, apuesta in sorted(opciones)[:3]:
            filas.append({"Partido": f"{a} - {b}", "Apuesta": apuesta, "Prob %": round(p * 100), "Cuota mínima": round(1 / p, 2)})
    if filas:
        st.dataframe(pd.DataFrame(filas), hide_index=True)
    else:
        st.write("Ahora mismo no hay ninguna.")
