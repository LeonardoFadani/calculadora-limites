"""Testes automáticos: limites clássicos com resposta conhecida."""
import sympy as sp
from calculadora_limites import ler_expressao, ler_ponto, ler_lado, calcular_limite, descobrir_variavel

NE = "NAO EXISTE"
CASOS = [
    # (função, ponto, lado, esperado)
    ("sen(x)/x", "0", "", "1"),
    ("(x^2-1)/(x-1)", "1", "", "2"),
    ("(x^3-8)/(x-2)", "2", "", "12"),
    ("(raiz(x)-2)/(x-4)", "4", "", "1/4"),
    ("(1-cos(x))/x^2", "0", "", "1/2"),
    ("(1+1/x)^x", "inf", "", "E"),
    ("(1+x)^(1/x)", "0", "", "E"),
    ("(e^x-1)/x", "0", "", "1"),
    ("ln(x)/x", "inf", "", "0"),
    ("x ln(x)", "0", "+", "0"),
    ("x^x", "0", "+", "1"),
    ("1/x", "0", "", NE),
    ("1/x", "0", "+", "oo"),
    ("1/x", "0", "-", "-oo"),
    ("1/x^2", "0", "", "oo"),
    ("|x|/x", "0", "", NE),
    ("abs(x)/x", "0", "+", "1"),
    ("sen(1/x)", "0", "", NE),
    ("x sen(1/x)", "0", "", "0"),
    ("sen(x)", "inf", "", NE),
    ("(3x^2+2x)/(5x^2-1)", "inf", "", "3/5"),
    ("(3x^2+2x)/(5x^2-1)", "-inf", "", "3/5"),
    ("raiz(x^2+x)-x", "inf", "", "1/2"),
    ("x/raiz(x^2+1)", "-inf", "", "-1"),
    ("tg(x)", "pi/2", "", NE),
    ("tg(x)", "pi/2", "-", "oo"),
    ("e^(-x)", "inf", "", "0"),
    ("e^(1/x)", "0", "", NE),
    ("arctg(x)", "inf", "", "pi/2"),
    ("(2^x-1)/x", "0", "", "log(2)"),
    ("x^2+3x-1", "2", "", "9"),
    ("(sen(3x))/(sen(5x))", "0", "", "3/5"),
    ("(tg(x)-sen(x))/x^3", "0", "", "1/2"),
    ("(x-sen(x))/x^3", "0", "", "1/6"),
    ("cbrt(x)", "-8", "", "-2"),
    ("x^(1/3)", "8", "", "2"),
    ("log(x)", "100", "", "2"),
    ("(1+2/x)^(3x)", "inf", "", "exp(6)"),
    ("floor(x)", "1", "", NE),
    ("1/(x-3)", "3", "+", "oo"),
    ("t^2/(t-1)", "1", "-", "-oo"),
    ("(cos(x)-1)/x", "0", "", "0"),
    ("x^2 e^(-x)", "inf", "", "0"),
    ("ln(x)", "0", "+", "-oo"),
    ("5", "3", "", "5"),
    ("(x^(1/3)-2)/(x-8)", "8", "", "1/12"),
    ("x^(1/3)", "-8", "", "-2"),
    ("cbrt(x)/x", "0", "", "oo"),
    ("x^(2/3)", "-1", "", "1"),
    ("ceil(x)", "2", "+", "3"),
    ("(raiz(1+x)-1)/x", "0", "", "1/2"),
    ("(x^2-4)/|x-2|", "2", "", NE),
    ("(1-cos(x))/(x sen(x))", "0", "", "1/2"),
    ("x^(1/x)", "inf", "", "1"),
    ("(x^2+1)/(x-1)", "inf", "", "oo"),
]

falhas = 0
for txt, p, l, esp in CASOS:
    f = ler_expressao(txt); x = descobrir_variavel(f)
    info = calcular_limite(f, x, ler_ponto(p), ler_lado(l))
    obtido = sp.simplify(info["valor"]) if info["existe"] else NE
    ok = (obtido == NE) if esp == NE else (obtido != NE and sp.simplify(obtido - sp.sympify(esp)) == 0) or obtido == sp.sympify(esp)
    falhas += not ok
    print(f"{'OK ' if ok else 'FALHOU'}  lim {txt:28} x->{p}{l:2}  esperado={esp:10} obtido={obtido}")
print(f"\n{len(CASOS)-falhas}/{len(CASOS)} corretos")
