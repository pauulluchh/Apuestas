import math
import pandas as pd
import streamlit as st

@st.cache_resource
def almacen():
    return {"boleto": {}, "cuotas": {}}

def extras(previsto, poisson, partidos):
    filas = []
    for f in partidos.values():
        a, b = f["HomeTeam"], f["AwayTeam"]
        opciones = []
        for nombre, cols, lineas in [("Goles", ("FTHG", "FTAG"), [0.5, 1.5, 3.5, 4.5]),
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
            filas.append({"Partido": f"{a} - {b}", "Apuesta": apuesta, "Probabilidad %": round(p * 100)})
    return filas

def cambiar(key, filas):
    datos = almacen()
    for i, cambio in st.session_state[key]["edited_rows"].items():
        f = filas[int(i)]
        clave = (f["Partido"], f["Apuesta"])
        if cambio.get("Cuota"):
            datos["cuotas"][clave] = cambio["Cuota"]
        if cambio.get("✔", clave in datos["boleto"]):
            datos["boleto"][clave] = (cambio.get("Cuota") or f["Cuota"], f["Prob %"] / 100)
        else:
            datos["boleto"].pop(clave, None)
    st.session_state.version += 1

def vaciar():
    almacen()["boleto"].clear()
    st.session_state.version = st.session_state.get("version", 0) + 1

def ver(mejores, previsto, poisson, partidos):
    datos = almacen()
    boleto, cuotas = datos["boleto"], datos["cuotas"]
    version = st.session_state.setdefault("version", 0)
    filas = []
    for m in mejores + extras(previsto, poisson, partidos):
        p = m["Probabilidad %"]
        real = cuotas.get((m["Partido"], m["Apuesta"]), m.get("Cuota"))
        cuota = real or max(round(93 / p, 2), 1.01)
        filas.append({"Partido": m["Partido"], "Apuesta": m["Apuesta"], "Prob %": p, "Cuota": float(cuota),
                      "Tipo": "Real" if real else "≈ estimada",
                      "Valor %": round(p * real - 100) if real else None, "Aviso": m.get("Aviso", "")})
    if filas:
        filas.sort(key=lambda f: (f["Valor %"] or 0, f["Prob %"]), reverse=True)
        t = pd.DataFrame(filas)
        t.insert(0, "✔", [(f["Partido"], f["Apuesta"]) in boleto for f in filas])
        key = f"tabla {version} {filas[0]['Partido']}"
        st.data_editor(t, key=key, hide_index=True,
                       disabled=["Partido", "Apuesta", "Prob %", "Tipo", "Valor %", "Aviso"],
                       column_config={"Cuota": st.column_config.NumberColumn(min_value=1.01, step=0.01, format="%.2f")},
                       on_change=cambiar, args=(key, filas))
        st.caption("≈ estimada: no es de ninguna casa.")
    else:
        st.write("Ahora mismo ninguna cumple los requisitos.")

    if not boleto:
        return
    st.subheader("🎟️ Mi combinada")
    for (partido, apuesta), (cuota, prob) in boleto.items():
        st.write(f"• {partido}: **{apuesta}** ({cuota:.2f})")
    total = math.prod(c for c, _ in boleto.values())
    prob = math.prod(p for _, p in boleto.values())
    if len({partido for partido, _ in boleto}) < len(boleto):
        st.warning("Hay varias apuestas del mismo partido: tu casa pagará otra cuota (a menudo menor). Comprueba además que no se contradigan.")
    dinero = st.number_input("Dinero a apostar (€)", min_value=0.0, value=5.0, step=1.0)
    st.metric("Cuota total", f"{total:.2f}")
    st.metric("Cobrarías", f"{dinero * total:.2f} €", f"{dinero * (total - 1):.2f} € de ganancia")
    st.caption(f"Probabilidad orientativa de acertar todo: {prob:.0%}.")
    st.button("Vaciar combinada", on_click=vaciar)
