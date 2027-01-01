import math
import pandas as pd
import streamlit as st

def cambiar(key, filas):
    boleto = st.session_state.boleto
    for i, cambio in st.session_state[key]["edited_rows"].items():
        m = filas[int(i)]
        if cambio.get("✔"):
            boleto[m["Partido"]] = (m["Apuesta"], m["Cuota"], m["Probabilidad %"] / 100)
        elif boleto.get(m["Partido"], ("",))[0] == m["Apuesta"]:
            boleto.pop(m["Partido"])
    st.session_state.version += 1

def ver(mejores):
    boleto = st.session_state.setdefault("boleto", {})
    version = st.session_state.setdefault("version", 0)
    filas = sorted(mejores, key=lambda m: m["Probabilidad %"], reverse=True)
    t = pd.DataFrame(filas)
    t.insert(0, "✔", [boleto.get(m["Partido"], ("",))[0] == m["Apuesta"] for m in filas])
    key = f"tabla {version} {filas[0]['Partido']}"
    st.data_editor(t, key=key, hide_index=True, disabled=[c for c in t.columns if c != "✔"],
                   on_change=cambiar, args=(key, filas))

    if not boleto:
        st.caption("Marca las casillas para crear tu combinada.")
        return
    st.subheader("🎟️ Mi combinada")
    for partido, (apuesta, cuota, prob) in boleto.items():
        st.write(f"• {partido}: **{apuesta}** ({cuota:.2f})")
    total = math.prod(c for _, c, _ in boleto.values())
    prob = math.prod(p for _, _, p in boleto.values())
    dinero = st.number_input("Dinero a apostar (€)", min_value=0.0, value=5.0, step=1.0)
    st.metric("Cuota total", f"{total:.2f}")
    st.metric("Cobrarías", f"{dinero * total:.2f} €", f"{dinero * (total - 1):.2f} € de ganancia")
    st.caption(f"Probabilidad de acertar todo según el modelo: {prob:.0%}.")
    st.button("Vaciar combinada", on_click=boleto.clear)
