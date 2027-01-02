import pandas as pd
import streamlit as st

def ver(a, b, probs, cuotas):
    datos = [(a, probs["Gana " + a], "#22c55e"), ("Empate", probs["Empate"], "#94a3b8"),
             (b, probs["Gana " + b], "#38bdf8")]
    barra = "".join(f'<div style="width:{p * 100}%;background:{c}"></div>' for _, p, c in datos)
    leyenda = "".join(f'<div style="text-align:center"><span style="color:{c}">●</span> {n}<br>'
                      f'<b style="font-size:22px">{p:.0%}</b></div>' for n, p, c in datos)
    st.markdown(f'<div style="display:flex;height:22px;border-radius:12px;overflow:hidden">{barra}</div>'
                f'<div style="display:flex;justify-content:space-between;margin:8px 0;color:white">{leyenda}</div>',
                unsafe_allow_html=True)
    with st.expander("Ver todos los datos"):
        st.dataframe(pd.DataFrame([{"Resultado": k, "Probabilidad %": round(p * 100), "Cuota justa": round(1 / p, 2),
                                    "Cuota": round(cuotas[k], 2) if pd.notna(cuotas[k]) else None}
                                   for k, p in probs.items()]), hide_index=True)
        st.caption("La cuota de 'o empate' es aproximada.")
