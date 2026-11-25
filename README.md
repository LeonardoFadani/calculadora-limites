# Calculadora de Limites

Calcula o limite de uma função de uma variável em um ponto (finito ou no infinito), pela esquerda, pela direita ou pelos dois lados.

O cálculo é **simbólico** (biblioteca [SymPy](https://www.sympy.org)), então a resposta vem exata — `1/2`, `e`, `ln(2)`, `π/2`, `+∞` — e não apenas uma aproximação. Cada resultado também é conferido com uma tabela de valores de f(x) cada vez mais próximos do ponto.

Quando o limite **não existe**, o programa diz o motivo: limites laterais diferentes (ex.: `|x|/x` em 0) ou função que oscila (ex.: `sen(1/x)` em 0).

## Requisitos

- Python 3.10 ou mais recente ([python.org/downloads](https://www.python.org/downloads/))
- Bibliotecas listadas em `requirements.txt` (instaladas pelos passos abaixo)

## Como rodar

### Linux / WSL / macOS

Na pasta do projeto:

```bash
./rodar.sh
```

Na primeira vez o script cria um ambiente virtual (`.venv`) e instala as bibliotecas; isso leva um ou dois minutos. Depois abra **http://localhost:8501** no navegador.

Para fazer manualmente:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

### Windows (sem WSL)

Dê dois cliques em `rodar.bat`, ou no Prompt de Comando, dentro da pasta do projeto:

```bat
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\streamlit run app.py
```

O navegador abre sozinho em **http://localhost:8501**. Para encerrar, pressione `Ctrl+C` no terminal.

> **Erro `externally-managed-environment` ao usar `pip`?** Isso acontece no Ubuntu/Debian quando se tenta instalar no Python do sistema. Use sempre o pip do ambiente virtual (`.venv/bin/pip`), como nos comandos acima.

## Usando a interface

1. Digite a função no campo **Função f(x)**.
2. Digite o ponto em **x tende a** (`0`, `2`, `pi/2`, `inf`, `-inf`...).
3. Escolha o lado: ambos, pela direita (x→a⁺) ou pela esquerda (x→a⁻).

O resultado aparece na hora, com:

- o limite em notação matemática;
- os limites laterais;
- o gráfico da função perto do ponto;
- a tabela de conferência numérica (clique para abrir).

A barra lateral tem exemplos prontos para clicar.

## Executável (Linux / WSL)

O arquivo `CalculadoraLimites` é um executável que já contém o Python e as bibliotecas, então não precisa instalar nada:

```bash
./CalculadoraLimites                        # modo interativo
./CalculadoraLimites "sen(x)/x" 0
./CalculadoraLimites "1/x" 0 +              # pela direita
./CalculadoraLimites "(1+1/x)^x" inf
```

Ele foi gerado com o PyInstaller e só roda em Linux/WSL. Para recriá-lo:

```bash
.venv/bin/pip install pyinstaller
.venv/bin/pyinstaller --onefile --name CalculadoraLimites --distpath . calculadora_limites.py
```

## Versão de terminal

Também é possível usar sem interface:

```bash
.venv/bin/python calculadora_limites.py                     # modo interativo
.venv/bin/python calculadora_limites.py "sen(x)/x" 0
.venv/bin/python calculadora_limites.py "1/x" 0 +            # pela direita
.venv/bin/python calculadora_limites.py "(1+1/x)^x" inf
```

(No Windows, troque `.venv/bin/python` por `.venv\Scripts\python`.)

## Como escrever as funções

| Escreva | Significado |
|---|---|
| `x^2` ou `x**2` | potência |
| `2x`, `3x(x+1)` | multiplicação (o `*` é opcional) |
| `raiz(x)`, `cbrt(x)`, `x^(1/3)` | raiz quadrada, raiz cúbica |
| `sen`, `cos`, `tg`, `cotg`, `sec`, `cossec` | trigonométricas (também aceita `sin`, `tan`...) |
| `arcsen`, `arccos`, `arctg` | trigonométricas inversas |
| `senh`, `cosh`, `tgh` | hiperbólicas |
| `e^x` ou `exp(x)` | exponencial |
| `ln(x)` | logaritmo natural |
| `log(x)` | logaritmo na base 10 |
| `log(x, 2)` | logaritmo em outra base |
| `\|x\|` ou `abs(x)` | módulo |
| `floor(x)`, `ceil(x)` | parte inteira (piso), teto |
| `pi`, `e` | constantes π e e |
| `inf`, `-inf` | +∞ e −∞ (no campo do ponto) |

Raízes de índice ímpar são reais, como em Cálculo: `x^(1/3)` em −8 vale −2.

## Exemplos

| Função | Ponto | Resultado |
|---|---|---|
| `sen(x)/x` | `0` | 1 |
| `(x^2-1)/(x-1)` | `1` | 2 |
| `(raiz(x)-2)/(x-4)` | `4` | 1/4 |
| `(1-cos(x))/x^2` | `0` | 1/2 |
| `(1+1/x)^x` | `inf` | e |
| `(3x^2+2x)/(5x^2-1)` | `inf` | 3/5 |
| `raiz(x^2+x)-x` | `inf` | 1/2 |
| `1/x^2` | `0` | +∞ |
| `1/x` | `0` | não existe (−∞ pela esquerda, +∞ pela direita) |
| `\|x\|/x` | `0` | não existe (−1 pela esquerda, 1 pela direita) |
| `sen(1/x)` | `0` | não existe (oscila entre −1 e 1) |
| `x sen(1/x)` | `0` | 0 |

## Testes

`testes.py` verifica 55 limites clássicos com resposta conhecida:

```bash
.venv/bin/python testes.py
```

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `calculadora_limites.py` | leitura da função, cálculo do limite e versão de terminal |
| `app.py` | interface gráfica (Streamlit) |
| `testes.py` | testes automáticos |
| `rodar.sh` / `rodar.bat` | atalhos para abrir a interface |
| `requirements.txt` | bibliotecas necessárias |
