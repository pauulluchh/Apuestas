import math
import pandas as pd
import streamlit as st
import emojis, estilo, clasificacion, racha, calendario

estilo.aplicar()
web = "https://www.football-data.co.uk/"
ligas = {"LaLiga": "SP1", "Segunda": "SP2", "Premier League": "E0", "Championship": "E1", "Serie A": "I1", "Serie B": "I2", "Bundesliga": "D1", "Ligue 1": "F1", "Portugal": "P1", "Holanda": "N1", "Belgica": "B1", "Turquia": "T1", "Grecia": "G1", "Escocia": "SC0"}
banderas = {"LaLiga": "🇪🇸", "Segunda": "🇪🇸 2", "Premier League": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "Championship": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 2", "Serie A": "🇮🇹", "Serie B": "🇮🇹 2", "Bundesliga": "🇩🇪", "Ligue 1": "🇫🇷", "Portugal": "🇵🇹", "Holanda": "🇳🇱", "Belgica": "🇧🇪", "Turquia": "🇹🇷", "Grecia": "🇬🇷", "Escocia": "🏴󠁧󠁢󠁳󠁣󠁴󠁿"}
cod = ligas[st.selectbox("Liga", list(ligas), format_func=lambda x: f"{banderas[x]} {x}")]
anterior = pd.read_csv(web + "mmz4281/2526/" + cod + ".csv")
actual = pd.read_csv(web + "mmz4281/2627/" + cod + ".csv")
datos = pd.concat([anterior, actual]).dropna(subset=["FTHG", "FTAG"])

import detalles; detalles.escudos(cod)
def poisson(k, m):
    return m ** k * math.exp(-m) / math.factorial(k)

def previsto(a, b, cl, cv):
    casa, fuera = datos[datos["HomeTeam"] == a], datos[datos["AwayTeam"] == b]
    return (casa[cl].mean() * fuera[cl].mean() / datos[cl].mean(),
            fuera[cv].mean() * casa[cv].mean() / datos[cv].mean())

def pocos_datos(a, b):
    nuevos = [e for e in (a, b) if e not in set(anterior["HomeTeam"])]
    n = min((datos["HomeTeam"] == a).sum(), (datos["AwayTeam"] == b).sum())
    return bool(nuevos) or n < 10

def calcular(a, b):
    gl, gv = previsto(a, b, "FTHG", "FTAG")
    if pd.isna(gl) or pd.isna(gv):
        return None
    m = {(i, j): poisson(i, gl) * poisson(j, gv) for i in range(11) for j in range(11)}
    def prob(cond):
        return sum(p for (i, j), p in m.items() if cond(i, j)) / sum(m.values())
    return {"Gana " + a: prob(lambda i, j: i > j), "Empate": prob(lambda i, j: i == j),
            "Gana " + b: prob(lambda i, j: i < j), a + " o empate": prob(lambda i, j: i >= j),
            b + " o empate": prob(lambda i, j: i <= j), "Más de 2.5 goles": prob(lambda i, j: i + j > 2),
            "Menos de 2.5 goles": prob(lambda i, j: i + j < 3)}

def cuotas_de(f, a, b):
    doble = lambda x, y: 1 / (1 / f.get(x, float("nan")) + 1 / f.get(y, float("nan")))
    return {"Gana " + a: f.get("MaxH"), "Empate": f.get("MaxD"), "Gana " + b: f.get("MaxA"),
            a + " o empate": doble("B365H", "B365D"), b + " o empate": doble("B365A", "B365D"),
            "Más de 2.5 goles": f.get("Max>2.5"), "Menos de 2.5 goles": f.get("Max<2.5")}

def ver_partidos():
    calendario.ver(cod)
    import directo; directo.hoy(cod)
    fx = pd.read_csv(web + "fixtures.csv", encoding="utf-8-sig")
    fx = fx[fx["Div"] == cod].copy()
    fx["Cuando"] = pd.to_datetime(fx["Date"] + " " + fx["Time"], dayfirst=True).dt.tz_localize("Europe/London").dt.tz_convert("Europe/Madrid")
    fx = fx[fx["Cuando"] > pd.Timestamp.now(tz="Europe/Madrid")].sort_values("Cuando").head(5)
    st.subheader("Próximos partidos")
    if fx.empty:
        st.info("Todavía no hay cuotas publicadas de esta liga.")
        return
    partidos, mejores = {}, []
    for _, f in fx.iterrows():
        a, b = f["HomeTeam"], f["AwayTeam"]
        nombre = f["Cuando"].strftime("%d/%m %H:%M") + "  " + a + " - " + b
        partidos[nombre] = f
        estilo.tarjeta(nombre, a, b)
        probs = calcular(a, b)
        if probs is None:
            continue
        cuotas = cuotas_de(f, a, b)
        for k, p in probs.items():
            c = cuotas[k]
            if pd.notna(c) and p >= 0.45 and p * c > 1:
                mejores.append({"Partido": a + " - " + b, "Apuesta": k, "Probabilidad %": round(p * 100),
                                "Cuota": round(c, 2), "Aviso": "⚠️ pocos datos" if pocos_datos(a, b) else ""})
    st.subheader("Mejores apuestas según el modelo")
    import combinada; combinada.ver(mejores, previsto, poisson, partidos)

    st.subheader("Detalle del partido")
    f = partidos[st.selectbox("Partido", list(partidos), key="det" + cod)]
    a, b = f["HomeTeam"], f["AwayTeam"]
    probs = calcular(a, b)
    if probs is None:
        st.warning("No hay datos suficientes para calcular este partido.")
        return
    if pocos_datos(a, b):
        st.warning("⚠️ Pocos datos (recién llegado a la liga o pocos partidos): fíate menos de este cálculo.")
    cuotas = cuotas_de(f, a, b)
    st.dataframe(pd.DataFrame([{"Resultado": k, "Probabilidad %": round(p * 100), "Cuota justa": round(1 / p, 2), "Cuota": round(cuotas[k], 2) if pd.notna(cuotas[k]) else None} for k, p in probs.items()]), hide_index=True)
    st.caption("La cuota de 'o empate' es aproximada.")

    st.subheader("Opciones con cuota media-baja")
    buenas = sorted([(k, p, cuotas[k]) for k, p in probs.items() if pd.notna(cuotas[k]) and 1.40 <= cuotas[k] <= 1.75], key=lambda x: x[1], reverse=True)[:3]
    if not buenas:
        st.write("No hay ninguna en ese rango.")
    for k, p, c in buenas:
        aviso = "✅ compensa según el modelo" if p * c > 1 else "⚠️ paga menos de lo justo"
        st.write(f"**{k}**: cuota {c:.2f}, probabilidad {p:.0%}. {aviso}")

    st.subheader("Cuotas por casa")
    st.dataframe(pd.DataFrame([{"Casa": casa, "Gana " + a: f.get(c + "H"), "Empate": f.get(c + "D"), "Gana " + b: f.get(c + "A")} for casa, c in {"Bet365": "B365", "Bwin": "BW"}.items()]), hide_index=True)

    import mas; mas.ver(previsto, poisson, a, b)
    import detalles; detalles.cara_a_cara(web, cod, a, b)
    st.subheader("Estadísticas esperadas")
    filas = []
    for nombre, (cl, cv) in {"Goles": ("FTHG", "FTAG"), "Tiros": ("HS", "AS"), "Tiros a puerta": ("HST", "AST"), "Córners": ("HC", "AC"), "Amarillas": ("HY", "AY")}.items():
        l, v = previsto(a, b, cl, cv)
        filas.append({"Dato": nombre, a: round(l, 1), b: round(v, 1), "Total": round(l + v, 1)})
    l, v = previsto(a, b, "HS", "AS")
    lp, vp = previsto(a, b, "HST", "AST")
    filas.append({"Dato": "Tiros no a puerta", a: round(l - lp, 1), b: round(v - vp, 1), "Total": round(l - lp + v - vp, 1)})
    st.dataframe(pd.DataFrame(filas), hide_index=True)

t1, t2, t3, t4, t5 = st.tabs(["⚽ Partidos", "🏆 Clasificación", "📈 Rachas", "👟 Jugadores", "🔴 Live"])
with t1:
    ver_partidos()
with t2:
    clasificacion.ver(datos)
with t3:
    racha.ver(datos)
import jugadores
with t4:
    jugadores.ver(cod)
import calculadora
calculadora.ver()
import directo
with t5:
    directo.live()
import historial
historial.ver(cod, datos, web, calcular, cuotas_de, previsto, poisson)
