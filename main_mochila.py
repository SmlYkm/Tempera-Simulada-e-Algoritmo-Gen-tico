import matplotlib.pyplot as plt
import random

from algoritmo_genetico_mochila import algoritmo_genetico
from tempera_simulada_mochila import tempera_simulada
from funcoes_auxiliares_mochila import (gera_instancia_mochila, calcular_valor,
                                        calcular_peso, solucao_otima_dp)

if __name__ == "__main__":
    for i in range(4):
        # ---- Parâmetros da instância ----
        n_itens = 25
        n_iteracoes = 300  # número de gerações/iterações fixo para AG e TS

        # ---- Gera instância da mochila ----
        pesos, valores, capacidade = gera_instancia_mochila(
            n_itens, peso_max=50,
            valor_max=200,
            fator_capacidade=0.3,
            seed=42 + i
        )
        print(f"Instância: {n_itens} itens | Capacidade: {capacidade}")
        print(f"Peso total disponível: {sum(pesos)}")
        print(f"Valor total disponível: {sum(valores)}")

        # ---- Solução ótima (DP) para validação ----
        if n_itens <= 200:
            sol_otima, valor_otimo = solucao_otima_dp(pesos, valores, capacidade)
            print(f"Valor ótimo (DP): {valor_otimo}")
        else:
            valor_otimo = None
            print("Solução ótima não calculada (instância muito grande para DP)")

        # ---- Algoritmo Genético ----
        melhor_sol_ag, melhor_valor_ag, historico_ag, valores_pop_ag = algoritmo_genetico(
            pesos, valores, capacidade,
            populacao_tam=200, geracoes=n_iteracoes,
            prob_crossover=0.85, prob_mutacao=0.02, n_torneio=3
        )

        # Valor médio e melhor valor por geração do AG
        media_ag = [sum(vals) / len(vals) for vals in valores_pop_ag]
        melhor_ag = [max(vals) for vals in valores_pop_ag]

        # ---- Têmpera Simulada ----
        temperatura_inicial = 1000
        temperatura_minima = 1
        taxa_resfriamento = 0.95

        melhor_sol_ts, historico_ts = tempera_simulada(
            pesos, valores, capacidade,
            temperatura_inicial, temperatura_minima, taxa_resfriamento,
            max_iter=n_iteracoes
        )

        # Melhor valor acumulado no TS
        melhor_ts = [max(historico_ts[:i + 1]) for i in range(len(historico_ts))]

        # ---- Gráfico ----
        plt.figure(figsize=(12, 6))
        plt.plot(media_ag, label='Valor médio AG', color='blue')
        plt.plot(melhor_ag, label='Melhor valor AG', color='cyan')
        if valor_otimo:
            plt.axhline(y=valor_otimo, color='green', linestyle='--', label=f'Ótimo (DP): {valor_otimo}')
        plt.xlabel('Iterações / Gerações')
        plt.ylabel('Valor')
        plt.title('AG - Problema da Mochila 0/1')
        plt.legend()
        plt.grid(True)
        plt.show()

        plt.figure(figsize=(12, 6))
        plt.plot(historico_ts, label='Valor TS', color='red')
        #plt.plot(melhor_ts, label='Melhor valor TS', color='orange')
        #if valor_otimo:
        #    plt.axhline(y=valor_otimo, color='green', linestyle='--', label=f'Ótimo (DP): {valor_otimo}')
        plt.xlabel('Iterações / Gerações')
        plt.ylabel('Valor')
        plt.title('TS - Problema da Mochila 0/1')
        plt.legend()
        plt.grid(True)
        plt.show()

        # ---- Impressão dos melhores resultados ----
        print("\n" + "=" * 60)
        print("RESULTADOS FINAIS")
        print("=" * 60)
        print(f"AG - Melhor valor: {melhor_valor_ag}")
        print(f"AG - Peso: {calcular_peso(melhor_sol_ag, pesos)} / {capacidade}")
        print(f"AG - Itens selecionados: {sum(melhor_sol_ag)} de {n_itens}")

        valor_ts = calcular_valor(melhor_sol_ts, valores)
        print(f"TS - Melhor valor: {valor_ts}")
        print(f"TS - Peso: {calcular_peso(melhor_sol_ts, pesos)} / {capacidade}")
        print(f"TS - Itens selecionados: {sum(melhor_sol_ts)} de {n_itens}")

        if valor_otimo:
            print(f"\nGap AG: {(1 - melhor_valor_ag / valor_otimo) * 100:.2f}%")
            print(f"Gap TS: {(1 - valor_ts / valor_otimo) * 100:.2f}%")
