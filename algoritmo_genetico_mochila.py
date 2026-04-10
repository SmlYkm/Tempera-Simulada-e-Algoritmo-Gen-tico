# Neste arquivo, contém o Algoritmo Genético para o Problema da Mochila 0/1.
# As funções auxiliares do AG ficam dentro da função principal por clareza.

import random

from funcoes_auxiliares_mochila import (solucao_gulosa, reparar, calcular_valor,
                                        calcular_peso, eh_viavel)


def algoritmo_genetico(pesos, valores, capacidade, populacao_tam=200, geracoes=500,
                       prob_crossover=0.85, prob_mutacao=0.02, n_torneio=3):
    n = len(pesos)

    def inicializa_populacao():
        """1 solução gulosa + restante aleatório (garante qualidade + diversidade)."""
        pop = [solucao_gulosa(pesos, valores, capacidade)]
        for _ in range(populacao_tam - 1):
            ind = [random.randint(0, 1) for _ in range(n)]
            ind = reparar(ind, pesos, valores, capacidade)
            pop.append(ind)
        return pop

    def fitness(individuo):
        """Valor total da mochila (quanto maior, melhor)."""
        return calcular_valor(individuo, valores)

    def torneio(populacao, fitnesses, k=n_torneio):
        """Seleção por torneio: escolhe k aleatórios, retorna o melhor."""
        selecionados = random.sample(list(zip(populacao, fitnesses)), k)
        selecionados.sort(key=lambda x: x[1], reverse=True)
        return selecionados[0][0][:]

    def crossover_uniforme(pai1, pai2):
        """Cada gene é herdado de um pai aleatório (reflete independência dos itens)."""
        filho = [0] * n
        for i in range(n):
            filho[i] = pai1[i] if random.random() < 0.5 else pai2[i]
        return filho

    def mutacao(individuo):
        """Flip de cada bit com probabilidade prob_mutacao."""
        for i in range(n):
            if random.random() < prob_mutacao:
                individuo[i] = 1 - individuo[i]
        return individuo

    # Inicialização
    populacao_atual = inicializa_populacao()
    melhor_solucao = None
    melhor_valor = -1
    historico_melhores = []
    valores_populacao = []

    for geracao in range(geracoes):
        # Avalia população
        fitnesses = [fitness(ind) for ind in populacao_atual]
        valores_populacao.append(fitnesses[:])

        # Atualiza melhor global
        idx_melhor = fitnesses.index(max(fitnesses))
        if fitnesses[idx_melhor] > melhor_valor:
            if eh_viavel(populacao_atual[idx_melhor], pesos, capacidade):
                melhor_valor = fitnesses[idx_melhor]
                melhor_solucao = populacao_atual[idx_melhor][:]

        historico_melhores.append((melhor_solucao[:] if melhor_solucao else [], melhor_valor))

        # Elitismo: preserva os 10% melhores
        num_elite = max(2, int(0.1 * populacao_tam))
        indices_ordenados = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i], reverse=True)
        selecionados = [populacao_atual[i][:] for i in indices_ordenados[:num_elite]]

        # Gera restante da nova população
        while len(selecionados) < populacao_tam:
            if random.random() < prob_crossover:
                pai1 = torneio(populacao_atual, fitnesses)
                pai2 = torneio(populacao_atual, fitnesses)
                filho = crossover_uniforme(pai1, pai2)
                filho = mutacao(filho)
                filho = reparar(filho, pesos, valores, capacidade)
                selecionados.append(filho)
            else:
                individuo = random.choice(selecionados)[:]
                individuo = mutacao(individuo)
                individuo = reparar(individuo, pesos, valores, capacidade)
                selecionados.append(individuo)

        populacao_atual = selecionados

    return melhor_solucao, melhor_valor, historico_melhores, valores_populacao
