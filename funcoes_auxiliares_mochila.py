# FUNÇÕES AUXILIARES PARA OS 2 ALGORITMOS PRINCIPAIS (AG E TS).
# Além disso, neste arquivo, tem funções para gerar instâncias do Problema da Mochila 0/1
# e calcular a solução ótima via Programação Dinâmica (para validação).

import random
import numpy as np


def gera_instancia_mochila(n, peso_max=50, valor_max=200, fator_capacidade=0.3, seed=None):
    """Gera uma instância aleatória do Problema da Mochila 0/1."""
    if seed is not None:
        random.seed(seed)
    pesos = [random.randint(1, peso_max) for _ in range(n)]
    valores = [random.randint(10, valor_max) for _ in range(n)]
    capacidade = int(sum(pesos) * fator_capacidade)
    return pesos, valores, capacidade


def solucao_aleatoria(n, pesos, capacidade):
    """Gera uma solução aleatória viável (vetor binário)."""
    solucao = [random.randint(0, 1) for _ in range(n)]
    solucao = reparar(solucao, pesos, valores=None, capacidade=capacidade)
    return solucao


def solucao_gulosa(pesos, valores, capacidade):
    """Gera solução inicial gulosa baseada na razão valor/peso."""
    n = len(pesos)
    razoes = [(valores[i] / pesos[i], i) for i in range(n)]
    razoes.sort(reverse=True)
    solucao = [0] * n
    peso_restante = capacidade
    for _, i in razoes:
        if pesos[i] <= peso_restante:
            solucao[i] = 1
            peso_restante -= pesos[i]
    return solucao


def calcular_valor(solucao, valores):
    """Calcula o valor total de uma solução."""
    return sum(s * v for s, v in zip(solucao, valores))


def calcular_peso(solucao, pesos):
    """Calcula o peso total de uma solução."""
    return sum(s * p for s, p in zip(solucao, pesos))


def eh_viavel(solucao, pesos, capacidade):
    """Verifica se a solução respeita a restrição de capacidade."""
    return calcular_peso(solucao, pesos) <= capacidade


def reparar(solucao, pesos, valores, capacidade):
    """
    Repara solução inviável removendo itens de menor razão valor/peso.
    Se valores for None, remove aleatoriamente.
    """
    solucao = solucao[:]
    if valores is None:
        # reparo simples: remove itens aleatoriamente
        while calcular_peso(solucao, pesos) > capacidade:
            indices_ativos = [i for i in range(len(solucao)) if solucao[i] == 1]
            if not indices_ativos:
                break
            solucao[random.choice(indices_ativos)] = 0
    else:
        while calcular_peso(solucao, pesos) > capacidade:
            indices_ativos = [i for i in range(len(solucao)) if solucao[i] == 1]
            if not indices_ativos:
                break
            # remove o item com menor razão valor/peso
            pior = min(indices_ativos, key=lambda i: valores[i] / pesos[i])
            solucao[pior] = 0
    return solucao


def flip_bit(solucao, pesos, valores, capacidade):
    """Gera vizinho invertendo 1 bit aleatório. Repara se inviável."""
    nova = solucao[:]
    i = random.randint(0, len(nova) - 1)
    nova[i] = 1 - nova[i]
    if not eh_viavel(nova, pesos, capacidade):
        nova = reparar(nova, pesos, valores, capacidade)
    return nova


def solucao_otima_dp(pesos, valores, capacidade):
    """Solução ótima via Programação Dinâmica (para validação)."""
    n = len(pesos)
    W = capacidade
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(W + 1):
            dp[i][w] = dp[i - 1][w]
            if pesos[i - 1] <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - pesos[i - 1]] + valores[i - 1])
    # backtracking
    solucao = [0] * n
    w = W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            solucao[i - 1] = 1
            w -= pesos[i - 1]
    return solucao, dp[n][W]
