import math
import random

from funcoes_auxiliares_mochila import solucao_gulosa, flip_bit, calcular_valor, eh_viavel


def tempera_simulada(
    pesos, valores, capacidade, temperatura_inicial, 
    temperatura_minima, taxa_resfriamento, max_iter=500
):
    n = len(pesos)

    # ==========================================
    # MODIFICAÇÃO: Solução inicial aleatória
    # ==========================================
    solucao_atual = [0] * n
    peso_atual = 0
    
    # Embaralha os índices para garantir total aleatoriedade
    indices = list(range(n))
    random.shuffle(indices)
    
    for i in indices:
        # 50% de chance de tentar colocar o item na mochila
        if random.random() < 0.5:
            # Só adiciona se não ultrapassar a capacidade
            if peso_atual + pesos[i] <= capacidade:
                solucao_atual[i] = 1
                peso_atual += pesos[i]
    # ==========================================    melhor_solucao = solucao_atual[:]    # Copia solução inicial
    melhor_solucao = solucao_atual[:]    # Copia solução inicial
    temperatura = temperatura_inicial    # Quanto maior temperatura, mais aceita problemas ruins

    historico_valores = []  # guarda o melhor valor por iteração, para gerar gráfico
    for _ in range(max_iter):
        historico_valores.append(calcular_valor(melhor_solucao, valores))

        # Gera vizinho (flip de 1 bit + reparo)
        solucao_nova = flip_bit(solucao_atual, pesos, valores, capacidade)    # Solução na vizinhança

        delta = calcular_valor(solucao_nova, valores) - calcular_valor(solucao_atual, valores)    # se solução nova é melhor, delta > 0

        # Critério de Metropolis
        if delta > 0:
            # melhoria: aceita sempre
            solucao_atual = solucao_nova
        else:
            # piora: aceita com probabilidade e^(delta/T)
            probabilidade = math.exp(delta / temperatura) if temperatura > 0 else 0
            if random.random() < probabilidade:
                solucao_atual = solucao_nova


        # Atualiza melhor solução global, se caiu no if, é a nova solução, desde que seja viavel, 
        # se caiu no else é a melhor solução da iteração anterior
        if calcular_valor(solucao_atual, valores) > calcular_valor(melhor_solucao, valores):
            if eh_viavel(solucao_atual, pesos, capacidade):
                melhor_solucao = solucao_atual[:]

        temperatura = max(temperatura * taxa_resfriamento, temperatura_minima)    # Atualiza probabilidade

    return melhor_solucao, historico_valores
