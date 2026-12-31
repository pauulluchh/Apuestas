import streamlit as st

def ver():
    st.markdown("""<style>
    .st-key-calc {position: fixed; left: 16px; bottom: 16px; z-index: 999; width: auto !important;}
    .st-key-calc button {background: #ffd21f; color: #111; border-radius: 30px; font-weight: bold; box-shadow: 0 4px 12px rgba(0,0,0,0.5);}
    </style>""", unsafe_allow_html=True)
    with st.container(key="calc"):
        with st.popover("🧮 Calculadora"):
            banca = st.number_input("Bankroll (€)", min_value=0.0, value=100.0, step=10.0)
            riesgo = st.slider("Riesgo por apuesta (%)", 0.5, 5.0, 1.0, 0.5)
            cuota = st.number_input("Cuota", min_value=1.01, value=1.50, step=0.05)
            importe = banca * riesgo / 100
            st.metric("Importe sugerido", f"{importe:.2f} €")
            st.metric("Ganancia si aciertas", f"{importe * (cuota - 1):.2f} €")
            st.caption(f"Cobrarías {importe * cuota:.2f} € en total. Si fallas, pierdes {importe:.2f} €.")
