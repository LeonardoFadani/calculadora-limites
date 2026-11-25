"""
Calculadora de Limites
======================

Calcula o limite de (praticamente) qualquer função de uma variável usando
cálculo simbólico (biblioteca SymPy) e confere o resultado numericamente.

Como usar:
    python calculadora_limites.py                      (modo interativo)
    python calculadora_limites.py "sen(x)/x" 0         (direto pela linha de comando)
    python calculadora_limites.py "1/x" 0 +            (limite lateral pela direita)
    python calculadora_limites.py "(1+1/x)^x" inf      (limite no infinito)

Notação aceita na função:
    potência:        x^2  ou  x**2
    multiplicação:   2x, 3x(x+1), x*sen(x)   (pode omitir o *)
    raiz:            raiz(x), sqrt(x), cbrt(x) (raiz cúbica), x^(1/3)
    trigonométricas: sen/sin, cos, tg/tan, cotg/cot, sec, cossec/csc
    inversas:        arcsen/asin, arccos/acos, arctg/atan
    exp. e log:      e^x, exp(x), ln(x) (natural), log(x) (base 10), log(x, b)
    outras:          abs(x) ou |x|, pi, e, senh, cosh, tgh
Ponto:  qualquer número/expressão (2, -1, pi/2, 1/3) ou inf, +inf, -inf
Lado:   ambos (padrão), + (direita) ou - (esquerda)
"""

import re
import sys

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# --------------------------------------------------------------------------
# Leitura da função digitada pelo usuário
# --------------------------------------------------------------------------

TRANSFORMACOES = standard_transformations + (
    implicit_multiplication_application,  # permite 2x, 3sen(x), x(x+1)...
    convert_xor,                          # permite ^ como potência
)

def _raiz_real(arg, n=3):
    """Raiz n-ésima REAL (ex.: raiz cúbica de -8 = -2, como no Cálculo)."""
    return sp.sign(arg) * sp.Abs(arg) ** sp.Rational(1, n) if n % 2 else sp.root(arg, n)


def _corrigir_raizes_impares(expr):
    """Troca x^(p/q), q ímpar, pela versão real: x^(1/3) de -8 vale -2."""
    def precisa(e):
        return (e.is_Pow and e.exp.is_Rational and not e.exp.is_Integer
                and e.exp.q % 2 == 1 and e.base.is_positive is not True)

    def troca(e):
        p, q = e.exp.p, e.exp.q
        return sp.sign(e.base) ** p * sp.Abs(e.base) ** sp.Rational(p, q)
    return expr.replace(precisa, troca)


def _log(arg, base=None):
    """log(x) = log na base 10 (convenção usada no Brasil); log(x, b) = base b."""
    return sp.log(arg, 10 if base is None else base)

NOMES = {
    # constantes
    "e": sp.E, "E": sp.E, "pi": sp.pi, "π": sp.pi,
    "inf": sp.oo, "oo": sp.oo, "infinito": sp.oo, "∞": sp.oo,
    # raízes
    "raiz": sp.sqrt, "sqrt": sp.sqrt, "cbrt": _raiz_real, "raizn": _raiz_real,
    # exponencial e logaritmos
    "exp": sp.exp, "ln": sp.log, "log": _log,
    # trigonométricas (nomes em português e inglês)
    "sen": sp.sin, "sin": sp.sin, "cos": sp.cos,
    "tg": sp.tan, "tan": sp.tan,
    "cotg": sp.cot, "cot": sp.cot, "sec": sp.sec,
    "cossec": sp.csc, "csc": sp.csc,
    "arcsen": sp.asin, "asen": sp.asin, "asin": sp.asin, "arcsin": sp.asin,
    "arccos": sp.acos, "acos": sp.acos,
    "arctg": sp.atan, "arctan": sp.atan, "atan": sp.atan,
    # hiperbólicas
    "senh": sp.sinh, "sinh": sp.sinh, "cosh": sp.cosh,
    "tgh": sp.tanh, "tanh": sp.tanh,
    # outras
    "abs": sp.Abs, "modulo": sp.Abs,
    "floor": sp.floor, "piso": sp.floor, "int": sp.floor,
    "ceiling": sp.ceiling, "ceil": sp.ceiling, "teto": sp.ceiling,
    "sign": sp.sign, "sgn": sp.sign, "sinal": sp.sign,
    "max": sp.Max, "min": sp.Min,
}

def _preparar_texto(texto: str) -> str:
    texto = texto.strip()
    texto = texto.replace(",", ".") if re.fullmatch(r"[\d,]+", texto) else texto
    texto = texto.replace("√", "sqrt").replace("·", "*").replace("×", "*")
    texto = texto.replace("−", "-")
    # |x+1|  ->  abs(x+1)   (resolve de dentro para fora)
    while "|" in texto:
        novo = re.sub(r"\|([^|]*)\|", r"abs(\1)", texto, count=1)
        if novo == texto:
            raise ValueError("Barras de módulo | | desbalanceadas.")
        texto = novo
    return texto

def ler_expressao(texto: str, raiz_real: bool = True):
    """Converte o texto digitado em uma expressão do SymPy."""
    texto = _preparar_texto(texto)
    if not texto:
        raise ValueError("Expressão vazia.")
    simbolos = {}
    # Toda letra solta que não é função/constante conhecida vira variável.
    for nome in set(re.findall(r"[A-Za-z_]\w*", texto)):
        if nome in NOMES:
            continue
        if len(nome) > 1 and re.search(rf"\b{nome}\s*\(", texto):
            raise ValueError(f"Função desconhecida: '{nome}'.")
        simbolos[nome] = sp.Symbol(nome, real=True)
    try:
        expr = parse_expr(texto, local_dict={**NOMES, **simbolos},
                          transformations=TRANSFORMACOES)
    except Exception as erro:  # noqa: BLE001
        raise ValueError(f"Não entendi a expressão '{texto}': {erro}") from None
    if not isinstance(expr, sp.Basic):
        expr = sp.sympify(expr)
    return _corrigir_raizes_impares(expr) if raiz_real else expr

def ler_ponto(texto: str):
    texto = texto.strip().lower().replace(" ", "")
    if texto in ("inf", "+inf", "oo", "+oo", "infinito", "+infinito", "∞", "+∞"):
        return sp.oo
    if texto in ("-inf", "-oo", "-infinito", "-∞"):
        return -sp.oo
    ponto = ler_expressao(texto)
    if ponto.free_symbols:
        raise ValueError("O ponto não pode conter variáveis.")
    return ponto

def ler_lado(texto: str) -> str:
    texto = texto.strip().lower()
    if texto in ("", "ambos", "a", "+-", "0", "bilateral"):
        return "+-"
    if texto in ("+", "direita", "d", "r", "right"):
        return "+"
    if texto in ("-", "esquerda", "e", "l", "left"):
        return "-"
    raise ValueError("Lado inválido. Use '+', '-' ou deixe em branco para ambos.")

# --------------------------------------------------------------------------
# Cálculo do limite
# --------------------------------------------------------------------------

def _limite_simbolico(f, x, a, lado):
    """Calcula o limite com o SymPy. Retorna None se não for possível."""
    try:
        resultado = sp.limit(f, x, a, dir=lado)
    except Exception:  # noqa: BLE001
        return None
    if isinstance(resultado, sp.Limit):  # SymPy não conseguiu resolver
        return None
    return resultado

def _avaliar(f, x, valor):
    try:
        y = complex(f.evalf(30, subs={x: sp.Float(valor, 30)}))
    except Exception:  # noqa: BLE001
        return None
    if abs(y.imag) > 1e-9 * max(1.0, abs(y.real)):
        return None  # fora do domínio real
    return y.real

def tabela_numerica(f, x, a, lado):
    """Gera valores de f(x) cada vez mais próximos do ponto (para conferência)."""
    linhas = []
    if a in (sp.oo, -sp.oo):
        sinal = 1 if a == sp.oo else -1
        for k in range(1, 7):
            xv = sp.Integer(sinal * 10 ** k)
            linhas.append((xv, _avaliar(f, x, xv)))
        return {"": linhas}
    lados = {"+": [1], "-": [-1], "+-": [-1, 1]}[lado]
    tabelas = {}
    for s in lados:
        linhas = []
        for k in range(1, 7):
            xv = a + s * sp.Rational(1, 10 ** k)
            linhas.append((xv, _avaliar(f, x, xv)))
        tabelas["+" if s > 0 else "-"] = linhas
    return tabelas

def _e_infinito(v):
    return v in (sp.oo, -sp.oo, sp.zoo)

def _descrever_oscilacao(v):
    if not isinstance(v, sp.AccumBounds):
        return f"fica em {v}"
    return f"fica oscilando entre {formatar(v.min)} e {formatar(v.max)}"


def _oscila(v):
    return isinstance(v, sp.AccumBounds) or (v is not None and v.has(sp.AccumBounds))

def calcular_limite(f, x, a, lado="+-"):
    """
    Retorna um dicionário com:
        valor     -> o limite (expressão SymPy) ou None se não existe
        existe    -> True/False
        motivo    -> explicação quando o limite não existe
        laterais  -> limites pela esquerda e direita (quando calculados)
    """
    info = {"valor": None, "existe": False, "motivo": "", "laterais": {}}

    # Limite no infinito: só existe "um lado".
    if a in (sp.oo, -sp.oo):
        v = _limite_simbolico(f, x, a, "-" if a == sp.oo else "+")
        if v is None:
            info["motivo"] = "Não foi possível determinar o limite."
        elif _oscila(v):
            info["motivo"] = f"A função oscila e não se aproxima de nenhum valor ({_descrever_oscilacao(v)})."
        elif v == sp.zoo:
            info["motivo"] = "A função cresce em módulo sem sinal definido."
        else:
            info.update(valor=v, existe=True)
        return info

    lados = ["-", "+"] if lado == "+-" else [lado]
    for s in lados:
        info["laterais"][s] = _limite_simbolico(f, x, a, s)

    problemas = []
    for s, v in info["laterais"].items():
        nome = "esquerda" if s == "-" else "direita"
        if v is None:
            problemas.append(f"não foi possível calcular o limite pela {nome}")
        elif _oscila(v):
            problemas.append(f"pela {nome} a função oscila ({_descrever_oscilacao(v)})")
        elif v == sp.zoo:
            problemas.append(f"pela {nome} a função explode sem sinal definido")
    if problemas:
        info["motivo"] = "; ".join(problemas).capitalize() + "."
        return info

    valores = list(info["laterais"].values())
    if len(valores) == 2 and sp.simplify(valores[0] - valores[1]) != 0 \
            and valores[0] != valores[1]:
        info["motivo"] = (f"Os limites laterais são diferentes: "
                          f"pela esquerda = {formatar(valores[0])}, "
                          f"pela direita = {formatar(valores[1])}.")
        return info

    info.update(valor=sp.simplify(valores[0]), existe=True)
    return info

# --------------------------------------------------------------------------
# Exibição
# --------------------------------------------------------------------------

TRADUCAO_SAIDA = [
    (r"\*\*", "^"), (r"\bsqrt\b", "√"), (r"\bpi\b", "π"), (r"\bE\b", "e"),
    (r"\blog\b", "ln"), (r"\basin\b", "arcsen"), (r"\bacos\b", "arccos"),
    (r"\batan\b", "arctg"), (r"\bsinh\b", "senh"), (r"\btanh\b", "tgh"),
    (r"\bsin\b", "sen"), (r"\btan\b", "tg"), (r"\bcot\b", "cotg"),
    (r"\bcsc\b", "cossec"), (r"\bAbs\b", "abs"), (r"\bexp\b", "e^"),
]


def em_portugues(expr):
    texto = sp.sstr(expr)
    for padrao, troca in TRADUCAO_SAIDA:
        texto = re.sub(padrao, troca, texto)
    return texto


def formatar(v):
    if v == sp.oo:
        return "+∞"
    if v == -sp.oo:
        return "-∞"
    if v is None:
        return "?"
    texto = em_portugues(v)
    if not v.is_Rational and v.is_number and v.is_finite:
        texto += f"  ≈ {float(v):.10g}"
    return texto

def _formatar_num(y):
    if y is None:
        return "indefinido"
    if abs(y) > 1e12:
        return f"{y:.4e}"
    return f"{y:.10g}"

def mostrar_resultado(f, x, a, lado, mostrar_tabela=True, texto=None):
    seta = {"+-": "", "+": "⁺", "-": "⁻"}[lado] if a not in (sp.oo, -sp.oo) else ""
    print()
    ponto = {sp.oo: "+∞", -sp.oo: "-∞"}.get(a) or em_portugues(a)
    print(f"  lim   {texto or em_portugues(f)}")
    print(f"  {x}→{ponto}{seta}")
    print("  " + "-" * 50)

    info = calcular_limite(f, x, a, lado)

    if info["laterais"] and lado == "+-":
        for s, v in info["laterais"].items():
            nome = "esquerda (x→a⁻)" if s == "-" else "direita  (x→a⁺)"
            print(f"  Limite pela {nome}: {formatar(v)}")

    if info["existe"]:
        print(f"  RESULTADO: o limite é {formatar(info['valor'])}")
        if _e_infinito(info["valor"]):
            print("  (o limite é infinito: a função cresce sem limitação)")
    else:
        print("  RESULTADO: o limite NÃO EXISTE")
        print(f"  Motivo: {info['motivo']}")

    if mostrar_tabela:
        print("\n  Conferência numérica:")
        for s, linhas in tabela_numerica(f, x, a, lado).items():
            if s:
                print(f"   aproximando pela {'direita' if s == '+' else 'esquerda'}:")
            for xv, y in linhas:
                print(f"     {x} = {float(xv):<16.10g} f({x}) = {_formatar_num(y)}")
    print()
    return info

def descobrir_variavel(f):
    variaveis = sorted(f.free_symbols, key=lambda s: s.name)
    if len(variaveis) == 0:
        return sp.Symbol("x", real=True)
    if len(variaveis) == 1:
        return variaveis[0]
    nomes = ", ".join(v.name for v in variaveis)
    escolha = input(f"A função tem várias variáveis ({nomes}). Qual tende ao ponto? ").strip()
    for v in variaveis:
        if v.name == escolha:
            return v
    raise ValueError(f"Variável '{escolha}' não está na função.")

# --------------------------------------------------------------------------
# Programa principal
# --------------------------------------------------------------------------

def modo_interativo():
    print("=" * 56)
    print("              CALCULADORA DE LIMITES")
    print("=" * 56)
    print(" Exemplos de função: sen(x)/x   (x^2-1)/(x-1)   (1+1/x)^x")
    print(" Ponto: um número, pi/2, inf ou -inf")
    print(" Lado: + (direita), - (esquerda) ou Enter para ambos")
    print(" Digite 'sair' para encerrar.\n")
    while True:
        try:
            texto_f = input("f(x) = ").strip()
            if texto_f.lower() in ("sair", "exit", "q", "quit"):
                break
            if not texto_f:
                continue
            f = ler_expressao(texto_f)
            x = descobrir_variavel(f)
            a = ler_ponto(input(f"{x} tende a: "))
            lado = "+-"
            if a not in (sp.oo, -sp.oo):
                lado = ler_lado(input("Lado (+, - ou Enter p/ ambos): "))
            mostrar_resultado(f, x, a, lado, texto=texto_f)
        except ValueError as erro:
            print(f"  Erro: {erro}\n")
        except (KeyboardInterrupt, EOFError):
            print()
            break

def main(argv):
    if len(argv) <= 1:
        modo_interativo()
        return
    if argv[1] in ("-h", "--help", "ajuda"):
        print(__doc__)
        return
    try:
        f = ler_expressao(argv[1])
        x = descobrir_variavel(f)
        a = ler_ponto(argv[2] if len(argv) > 2 else "0")
        lado = ler_lado(argv[3]) if len(argv) > 3 else "+-"
        mostrar_resultado(f, x, a, lado, texto=argv[1])
    except ValueError as erro:
        print(f"Erro: {erro}")
        sys.exit(1)

if __name__ == "__main__":
    main(sys.argv)
