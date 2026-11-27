# Divisor de despesas de viagem (terminal)

pessoas = []
gastos = []   # cada gasto: {"pagador": str, "descricao": str, "valor": float}
K = 0         # numero-chave, definido na funcao iniciar_k()


# ---------- ENTRADAS VALIDADAS ----------

def ler_texto(mensagem):
    """Le um texto nao vazio."""
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        print("Entrada vazia! Tente novamente.")


def ler_valor(mensagem):
    """Le um valor numerico positivo (aceita virgula ou ponto)."""
    while True:
        texto = input(mensagem).strip().replace(",", ".")
        try:
            valor = float(texto)
        except ValueError:
            print("Digite apenas numeros (ex.: 25.50 ou 25,50).")
            continue
        if valor <= 0:
            print("O valor deve ser maior que zero.")
            continue
        return round(valor, 2)


def ler_matricula(mensagem):
    """Le uma matricula contendo apenas digitos."""
    while True:
        texto = input(mensagem).strip()
        if texto.isdigit():
            return texto
        print("A matricula deve conter apenas numeros.")


# ---------- NUMERO-CHAVE K ----------

def calcular_k(matriculas):
    """
    K = soma de todos os digitos das matriculas, reduzida a um unico
    digito (raiz digital). AJUSTE aqui se o professor definiu outra regra.
    """
    soma = sum(int(d) for m in matriculas for d in m)
    while soma > 9:
        soma = sum(int(d) for d in str(soma))
    return soma


def iniciar_k():
    """Pede as matriculas dos integrantes da equipe e define K."""
    global K
    print("\n--- Numero-chave K ---")
    qtd = 0
    while qtd < 1:
        texto = input("Quantos integrantes tem a equipe? ").strip()
        if texto.isdigit() and int(texto) >= 1:
            qtd = int(texto)
        else:
            print("Digite um numero inteiro maior que zero.")
    matriculas = [ler_matricula(f"Matricula do integrante {i + 1}: ")
                  for i in range(qtd)]
    K = calcular_k(matriculas)
    print(f"K = {K}  (usado como % de fundo de reserva sobre o total)")


# ---------- CADASTROS ----------

def cadastrar():
    nome = ler_texto("Nome do viajante: ").title()
    if nome in pessoas:
        print("Esse viajante ja esta cadastrado!")
        return
    pessoas.append(nome)
    print("Viajante cadastrado!")


def listar_pessoas():
    if not pessoas:
        print("Nenhum viajante cadastrado.")
        return
    print("\nViajantes:")
    for i, nome in enumerate(pessoas, 1):
        print(f"{i}. {nome}")


def adicionar_gasto():
    if not pessoas:
        print("Cadastre os viajantes primeiro!")
        return
    nome = ler_texto("Quem pagou? ").title()
    if nome not in pessoas:
        print("Pessoa nao cadastrada!")
        return
    descricao = ler_texto("Descricao do gasto: ")
    valor = ler_valor("Valor: R$ ")
    gastos.append({"pagador": nome, "descricao": descricao, "valor": valor})
    print("Gasto registrado!")


def listar_gastos():
    if not gastos:
        print("Nenhum gasto registrado.")
        return
    print("\nGastos:")
    for g in gastos:
        print(f"{g['pagador']} - {g['descricao']} - R$ {g['valor']:.2f}")


# ---------- CALCULOS (recebem dados por parametro, facilitando testes) ----------

def calcular_total(lista_gastos):
    return round(sum(g["valor"] for g in lista_gastos), 2)


def calcular_reserva(total, k):
    """Fundo de reserva = K% do total."""
    return round(total * k / 100, 2)


def calcular_saldos(lista_pessoas, lista_gastos):
    """Saldo = quanto pagou - sua parte. Positivo = a receber."""
    parte = calcular_total(lista_gastos) / len(lista_pessoas)
    saldos = {}
    for p in lista_pessoas:
        pago = sum(g["valor"] for g in lista_gastos if g["pagador"] == p)
        saldos[p] = round(pago - parte, 2)
    return saldos


def calcular_acertos(saldos):
    """Lista quem deve pagar quanto para quem (metodo guloso)."""
    devedores = sorted([[p, -s] for p, s in saldos.items() if s < -0.005],
                       key=lambda x: -x[1])
    credores = sorted([[p, s] for p, s in saldos.items() if s > 0.005],
                      key=lambda x: -x[1])
    acertos = []
    i = j = 0
    while i < len(devedores) and j < len(credores):
        valor = round(min(devedores[i][1], credores[j][1]), 2)
        acertos.append((devedores[i][0], credores[j][0], valor))
        devedores[i][1] = round(devedores[i][1] - valor, 2)
        credores[j][1] = round(credores[j][1] - valor, 2)
        if devedores[i][1] <= 0.005:
            i += 1
        if credores[j][1] <= 0.005:
            j += 1
    return acertos


# ---------- RELATORIOS ----------

def mostrar_divisao():
    if not pessoas:
        print("Cadastre os viajantes primeiro!")
        return
    if not gastos:
        print("Registre ao menos um gasto!")
        return
    total = calcular_total(gastos)
    reserva = calcular_reserva(total, K)
    print(f"\nTotal gasto: R$ {total:.2f}")
    print(f"Valor por pessoa: R$ {total / len(pessoas):.2f}")
    print(f"Fundo de reserva (K = {K}%): R$ {reserva:.2f} "
          f"(R$ {reserva / len(pessoas):.2f} por pessoa)")


def mostrar_saldo():
    if not pessoas:
        print("Nenhum viajante cadastrado!")
        return
    if not gastos:
        print("Registre ao menos um gasto!")
        return
    saldos = calcular_saldos(pessoas, gastos)
    print("\nSaldos:")
    for p, s in saldos.items():
        if s > 0:
            print(f"{p} tem a receber R$ {s:.2f}")
        elif s < 0:
            print(f"{p} deve R$ {abs(s):.2f}")
        else:
            print(f"{p} esta quitado")
    print("\nPara acertar as contas:")
    acertos = calcular_acertos(saldos)
    if not acertos:
        print("Ninguem precisa pagar ninguem.")
    for devedor, credor, valor in acertos:
        print(f"{devedor} paga R$ {valor:.2f} para {credor}")


# ---------- TESTE MANUAL x PROGRAMA ----------

def teste_manual():
    """
    Caso feito a mao: Ana pagou 90, Bruno pagou 30, Carla 0.
    Total = 120 | parte = 40 | reserva com K=10 = 12
    Saldos esperados: Ana +50, Bruno -10, Carla -40
    Substitua pelos SEUS dados reais e pelos calculos feitos no papel.
    """
    p = ["Ana", "Bruno", "Carla"]
    g = [{"pagador": "Ana", "descricao": "Hotel", "valor": 90.0},
         {"pagador": "Bruno", "descricao": "Comida", "valor": 30.0}]
    esperado = {"total": 120.0, "reserva": 12.0,
                "saldos": {"Ana": 50.0, "Bruno": -10.0, "Carla": -40.0}}

    obtido = {"total": calcular_total(g),
              "reserva": calcular_reserva(calcular_total(g), 10),
              "saldos": calcular_saldos(p, g)}

    print("\n--- Teste manual x programa ---")
    for chave in esperado:
        ok = esperado[chave] == obtido[chave]
        print(f"{chave}: esperado={esperado[chave]} | programa={obtido[chave]} "
              f"-> {'OK' if ok else 'DIFERENTE'}")


# ---------- MENU ----------

def menu():
    while True:
        print("\n===== DIVISOR DE DESPESAS =====")
        print("1 - Cadastrar viajante")
        print("2 - Listar viajantes")
        print("3 - Registrar gasto")
        print("4 - Listar gastos")
        print("5 - Calcular divisao")
        print("6 - Mostrar saldo e acertos")
        print("7 - Teste manual x programa")
        print("0 - Sair")

        opcao = input("Escolha: ").strip()

        if opcao == "1":
            cadastrar()
        elif opcao == "2":
            listar_pessoas()
        elif opcao == "3":
            adicionar_gasto()
        elif opcao == "4":
            listar_gastos()
        elif opcao == "5":
            mostrar_divisao()
        elif opcao == "6":
            mostrar_saldo()
        elif opcao == "7":
            teste_manual()
        elif opcao == "0":
            print("Programa encerrado!")
            break
        else:
            print("Opcao invalida!")


if __name__ == "__main__":
    iniciar_k()
    menu()
