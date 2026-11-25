"""
Interface gráfica da Calculadora de Limites.

Para abrir:   .venv/bin/streamlit run app.py
(abre uma página no navegador em http://localhost:8501)
"""

import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import sympy as sp

from calculadora_limites import (
    calcular_limite,
    ler_expressao,
    ler_ponto,
    tabela_numerica,
)

st.set_page_config(page_title="Calculadora de Limites", page_icon="∞", layout="centered")

# --------------------------------------------------------------------------
# Utilidades de exibição
# --------------------------------------------------------------------------

LATEX_PT = [
    (r"\\operatorname{sign}", r"\\operatorname{sgn}"),
    (r"\\sinh(?![a-zA-Z])", r"\\operatorname{senh}"),
    (r"\\tanh(?![a-zA-Z])", r"\\operatorname{tgh}"),
    (r"\\operatorname{asin}", r"\\operatorname{arcsen}"),
    (r"\\operatorname{atan}", r"\\operatorname{arctg}"),
    (r"\\asin(?![a-zA-Z])", r"\\operatorname{arcsen}"),
    (r"\\atan(?![a-zA-Z])", r"\\operatorname{arctg}"),
    (r"\\sin(?![a-zA-Z])", r"\\operatorname{sen}"),
    (r"\\tan(?![a-zA-Z])", r"\\operatorname{tg}"),
    (r"\\cot(?![a-zA-Z])", r"\\operatorname{cotg}"),
    (r"\\csc(?![a-zA-Z])", r"\\operatorname{cossec}"),
    (r"\\log(?![a-zA-Z])", r"\\ln"),
]


def latex(expr):
    if expr == sp.oo:
        return r"+\infty"
    if expr == -sp.oo:
        return r"-\infty"
    texto = sp.latex(expr)
    for padrao, troca in LATEX_PT:
        texto = re.sub(padrao, troca, texto)
    return texto


def latex_resultado(v):
    texto = latex(v)
    if v.is_number and v.is_finite and not v.is_Rational:
        texto += rf" \approx {float(v):.6g}"
    return texto


# --------------------------------------------------------------------------
# Gráfico
# --------------------------------------------------------------------------

def grafico(f, x, a, valor):
    try:
        fn = sp.lambdify(x, f, modules=["numpy"])
    except Exception:  # noqa: BLE001
        return None

    if a == sp.oo:
        xs = np.linspace(0.5, 60, 2000)
    elif a == -sp.oo:
        xs = np.linspace(-60, -0.5, 2000)
    else:
        a_num = float(a)
        w = max(2.0, abs(a_num) * 0.5)
        xs = np.linspace(a_num - w, a_num + w, 2001)
        xs = xs[np.abs(xs - a_num) > 1e-9]  # não avalia exatamente no ponto

    with np.errstate(all="ignore"):
        try:
            ys = np.asarray(fn(xs), dtype=complex) * np.ones_like(xs)
        except Exception:  # noqa: BLE001
            return None
    ys = np.where(np.abs(ys.imag) < 1e-9, ys.real, np.nan).astype(float)
    ys[~np.isfinite(ys)] = np.nan
    finitos = ys[np.isfinite(ys)]
    if finitos.size == 0:
        return None

    # Escala vertical robusta (ignora os "picos" das assíntotas)
    lo, hi = np.percentile(finitos, [5, 95])
    limite_finito = valor is not None and valor.is_finite
    if limite_finito:
        lo, hi = min(lo, float(valor)), max(hi, float(valor))
    margem = max((hi - lo) * 0.35, 1.0)
    lo, hi = lo - margem, hi + margem

    # Quebra a linha em saltos/assíntotas para não desenhar traços verticais
    salto = np.abs(np.diff(ys)) > (hi - lo) * 0.5
    ys[1:][salto] = np.nan

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name="f(x)",
                             line=dict(color="#4F46E5", width=3)))
    if limite_finito:
        fig.add_hline(y=float(valor), line_dash="dot", line_color="#DC2626",
                      annotation_text=f"L = {float(valor):.4g}")
    if a not in (sp.oo, -sp.oo):
        fig.add_vline(x=float(a), line_dash="dash", line_color="#64748B",
                      annotation_text=f"x = {float(a):.4g}")
        if limite_finito:
            fig.add_trace(go.Scatter(
                x=[float(a)], y=[float(valor)], mode="markers", name="limite",
                marker=dict(size=12, color="white",
                            line=dict(color="#DC2626", width=3))))
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10),
                      showlegend=False, yaxis_range=[lo, hi],
                      xaxis_title="x", yaxis_title="f(x)")
    return fig


# --------------------------------------------------------------------------
# Página
# --------------------------------------------------------------------------

EXEMPLOS = [
    ("sen(x)/x", "0"),
    ("(x^2-1)/(x-1)", "1"),
    ("(1+1/x)^x", "inf"),
    ("(raiz(x)-2)/(x-4)", "4"),
    ("|x|/x", "0"),
    ("1/x^2", "0"),
    ("sen(1/x)", "0"),
    ("(3x^2+2x)/(5x^2-1)", "inf"),
]

if "funcao" not in st.session_state:
    st.session_state.funcao = "sen(x)/x"
    st.session_state.ponto = "0"


def usar_exemplo(f, p):
    st.session_state.funcao = f
    st.session_state.ponto = p
    st.session_state.lado = "Ambos os lados"


with st.sidebar:
    st.header("Exemplos")
    for f_ex, p_ex in EXEMPLOS:
        st.button(f"{f_ex}   (x → {p_ex})", on_click=usar_exemplo,
                  args=(f_ex, p_ex), width="stretch")
    st.divider()
    st.header("Como escrever")
    st.markdown(
        """
| Escreva | Significa |
|---|---|
| `x^2` ou `2x` | potência, multiplicação |
| `raiz(x)`, `cbrt(x)` | raiz quadrada, cúbica |
| `sen`, `cos`, `tg` | trigonométricas |
| `arcsen`, `arctg` | inversas |
| `e^x`, `ln(x)` | exponencial, log natural |
| `log(x)` | log na base 10 |
| `\\|x\\|` ou `abs(x)` | módulo |
| `pi`, `e` | constantes |
| `inf`, `-inf` | ±infinito |
"""
    )

st.title("∞ Calculadora de Limites")
st.caption("Digite a função e o ponto. O limite é calculado de forma exata "
           "(cálculo simbólico) e conferido numericamente.")

st.text_input("Função f(x)", key="funcao", placeholder="ex.: (x^2-1)/(x-1)")
col1, col2 = st.columns([1, 2])
col1.text_input("x tende a", key="ponto", placeholder="0, pi/2, inf, -inf")
col2.radio("Lado", ["Ambos os lados", "Pela direita (x→a⁺)", "Pela esquerda (x→a⁻)"],
           key="lado", horizontal=True)

LADOS = {"Ambos os lados": "+-", "Pela direita (x→a⁺)": "+", "Pela esquerda (x→a⁻)": "-"}

try:
    f = ler_expressao(st.session_state.funcao)
    variaveis = sorted(f.free_symbols, key=lambda s: s.name)
    if len(variaveis) > 1:
        nome = st.selectbox("A função tem várias variáveis. Qual tende ao ponto?",
                            [v.name for v in variaveis])
        x = next(v for v in variaveis if v.name == nome)
    else:
        x = variaveis[0] if variaveis else sp.Symbol("x", real=True)
    a = ler_ponto(st.session_state.ponto)
except ValueError as erro:
    st.error(f"**Não consegui entender a entrada.** {erro}")
    st.stop()

infinito = a in (sp.oo, -sp.oo)
lado = "+-" if infinito else LADOS[st.session_state.lado]

with st.spinner("Calculando..."):
    info = calcular_limite(f, x, a, lado)

seta = "" if infinito else {"+-": "", "+": "^+", "-": "^-"}[lado]
f_exibir = ler_expressao(st.session_state.funcao, raiz_real=False)
expressao_lim = rf"\lim_{{{latex(x)} \to {{{latex(a)}}}{seta}}} {latex(f_exibir)}"

st.divider()
if info["existe"]:
    st.latex(rf"{expressao_lim} = {latex_resultado(info['valor'])}")
    if info["valor"] in (sp.oo, -sp.oo):
        st.info("O limite é infinito: a função cresce sem limitação perto do ponto.")
    else:
        st.success("O limite existe.")
else:
    st.latex(rf"{expressao_lim} \;\; \text{{não existe}}")
    st.error(f"**O limite não existe.** {info['motivo']}")

if lado == "+-" and info["laterais"]:
    c1, c2 = st.columns(2)
    esq, dir_ = info["laterais"].get("-"), info["laterais"].get("+")
    c1.markdown("**Pela esquerda**")
    c1.latex(rf"\lim_{{x \to {latex(a)}^-}} = {latex(esq) if esq is not None else '?'}")
    c2.markdown("**Pela direita**")
    c2.latex(rf"\lim_{{x \to {latex(a)}^+}} = {latex(dir_) if dir_ is not None else '?'}")

st.subheader("Gráfico")
fig = grafico(f, x, a, info["valor"] if info["existe"] else None)
if fig is not None:
    st.plotly_chart(fig, width="stretch")
else:
    st.caption("Não foi possível desenhar o gráfico desta função.")

with st.expander("Conferência numérica (tabela de valores)"):
    for s, linhas in tabela_numerica(f, x, a, lado).items():
        if s:
            st.markdown(f"**Aproximando pela {'direita' if s == '+' else 'esquerda'}**")
        st.dataframe(
            pd.DataFrame({
                "x": [f"{float(xv):.10g}" for xv, _ in linhas],
                "f(x)": [f"{y:.10g}" if y is not None else "indefinido"
                         for _, y in linhas],
            }),
            hide_index=True, width="stretch",
        )
