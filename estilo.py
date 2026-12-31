import streamlit as st

def aplicar():
    st.markdown("""<style>
    .stApp {background: repeating-linear-gradient(90deg, #0b3d20 0 80px, #0e4a27 80px 160px);}
    .block-container {background: rgba(8,15,25,0.92); border-radius: 20px; padding: 2rem; margin-top: 3rem;}
    h1 {color: #ffd21f; text-align: center;}
    h3 {color: #4ade80;}
    .tarjeta {background: #16233a; border-left: 6px solid #ffd21f; border-radius: 12px; padding: 12px; margin-bottom: 10px; color: white; text-align: center;}
    .escudo {display: inline-block; width: 42px; height: 42px; line-height: 42px; border-radius: 50%; font-weight: bold; margin: 0 8px;}
    </style>""", unsafe_allow_html=True)
    st.title("⚽ Próximas apuestas")

def escudo(equipo):
    color = sum(map(ord, equipo)) * 47 % 360
    return f'<span class="escudo" style="background:hsl({color},65%,40%)">{equipo[:3].upper()}</span>'

def tarjeta(nombre, a, b):
    st.markdown(f'<div class="tarjeta"><small>{nombre[:11]}</small><br>{escudo(a)} <b>{a}</b> vs <b>{b}</b> {escudo(b)}</div>', unsafe_allow_html=True)
