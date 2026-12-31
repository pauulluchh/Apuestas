import math
import streamlit as st

def cambiar(partido, apuesta, cuota, prob, key):
    boleto = st.session_state.boleto
    if st.session_state[key]:
        boleto[partido] = (apuesta, cuota, prob)
    else:
        boleto.pop(partido, None)

def ver(mejores):
    boleto = st.session_state.setdefault("boleto", {})
    st.markdown("**Marca las que quieras combinar**")
    for m in mejores:
        partido, apuesta = m["Partido"], m["Apuesta"]
        key = f"chk {partido} {apuesta}"
        st.session_state[key] = boleto.get(partido, ("",))[0] == apuesta
        st.checkbox(f"{partido}: {apuesta} ({m['Cuota']:.2f})", key=key, on_change=cambiar,
                    args=(partido, apuesta, m["Cuota"], m["Probabilidad %"] / 100, key))

    st.subheader("🎟️ Mi combinada")
    if not boleto:
        st.info("Todavía no has marcado ninguna apuesta.")
        return
    for partido, (apuesta, cuota, prob) in boleto.items():
        st.write(f"• {partido}: **{apuesta}** ({cuota:.2f})")
    total = math.prod(c for _, c, _ in boleto.values())
    prob = math.prod(p for _, _, p in boleto.values())
    dinero = st.number_input("Dinero a apostar (€)", min_value=0.0, value=5.0, step=1.0)
    st.metric("Cuota total", f"{total:.2f}")
    st.metric("Cobrarías", f"{dinero * total:.2f} €", f"{dinero * (total - 1):.2f} € de ganancia")
    st.caption(f"Probabilidad de acertar todo según el modelo: {prob:.0%}.")
    st.button("Vaciar combinada", on_click=boleto.clear)
