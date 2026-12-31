import streamlit as st
import estilo

lista = """alav:🔵⚪|espan:🦜|barcel:🔵🔴|ath madrid:🔴⚪|atl:🔴⚪|bilbao:🦁|athletic club:🦁|real madrid:👑|betis:💚|sevilla:🔴⚪|
valencia:🦇|villarreal:🟡|sociedad:🔵⚪|celta:🩵|osasuna:🔴|getafe:🔵|vallecano:⚡|girona:🔴⚪|mallorca:👹|levante:🐸|elche:🌴|
oviedo:🔵|santander:🟢⚪|racing:🟢⚪|coruna:🔵⚪|deportivo:🔵⚪|malaga:🔵⚪|arsenal:🔴💣|aston villa:🦁|bournemouth:🍒|brentford:🐝|
brighton:🕊️|chelsea:🔵🦁|crystal palace:🦅|everton:🔵|fulham:⚪⚫|leeds:🦚|liverpool:🔴🐦|man city:🩵|man united:👹|man utd:👹|
newcastle:⚫⚪|forest:🌳|sunderland:🐈‍⬛|tottenham:🐓|spurs:🐓|coventry:🐘|hull:🐯|ipswich:🚜|juventus:🦓|inter:🔵⚫|milan:🔴⚫|
roma:🐺|lazio:🦅|napoli:🔵|atalanta:⚫🔵|fiorentina:🟣|torino:🐂|bayern:🔴⚪|dortmund:🟡⚫|leverkusen:💊|paris:🗼|marseille:🩵⚪|lyon:🦁"""
iconos = [x.strip().split(":") for x in lista.split("|")]

def icono(nombre):
    for clave, emoji in iconos:
        if clave in str(nombre).lower():
            return emoji
    return ""

def con(nombre):
    texto = str(nombre)
    return texto if " - " in texto or not icono(texto) else icono(texto) + " " + texto

if not hasattr(st, "_emojis"):
    st._emojis = True
    menu, tabla, escudo = st.selectbox, st.dataframe, estilo.escudo

    def nuevo_menu(label, options, *args, **kw):
        if not args:
            kw.setdefault("format_func", con)
        return menu(label, options, *args, filter_mode=None, **kw)

    def nueva_tabla(data, *args, **kw):
        cols = [c for c in ("Equipo", "Rival") if c in getattr(data, "columns", [])]
        if cols:
            data = data.copy()
            for c in cols:
                data[c] = data[c].map(con)
        return tabla(data, *args, **kw)

    st.selectbox, st.dataframe = nuevo_menu, nueva_tabla
    estilo.escudo = lambda e: f'<span style="font-size:28px">{icono(e)}</span>' if icono(e) else escudo(e)
