import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import json
import os

def carregar_e_tratar(caminho_arquivo):
    print("Carregando dados...")
    df = pd.read_csv(caminho_arquivo)
    
    df['IDADE'] = pd.to_numeric(df['IDADE'], errors='coerce').fillna(0).astype(int)
    
    df['ANO_CHEGADA'] = pd.to_numeric(df['ANO_CHEGADA'], errors='coerce')
    
    dados_json = df.head(100).to_json(orient='records', force_ascii=False)
    with open('amostra_dados_luso.json', 'w', encoding='utf-8') as f:
        f.write(dados_json)
    print("Amostra JSON salva em 'amostra_dados_luso.json'.")
    
    return df

def filtrar_periodo(df):
    ano_inicio = 1829
    ano_fim = 1839
    print(f"Filtrando dados para o período de {ano_inicio} até {ano_fim}...")
    
    df_filtrado = df[(df['ANO_CHEGADA'] >= ano_inicio) & (df['ANO_CHEGADA'] <= ano_fim)]
    print(f"Registros filtrados: {len(df_filtrado)}")
    return df_filtrado

def calcular_estatisticas(df):
    print("Calculando estatísticas de IDADE...")
    idades_validas = df[df['IDADE'] > 0]['IDADE']
    if idades_validas.empty:
        return {"media": 0, "max": 0, "min": 0}
    
    estatisticas = {
        "media": idades_validas.mean(),
        "max": idades_validas.max(),
        "min": idades_validas.min()
    }
    return estatisticas

def armazenar_no_banco(df, nome_banco='luso_data.db'):
    print(f"Armazenando dados em {nome_banco}...")
    conexao = sqlite3.connect(nome_banco)
    df.to_sql('registros_1829_1839', conexao, if_exists='replace', index=False)
    conexao.close()
    print("Banco de dados atualizado.")

def gerar_graficos(df_filtrado):
    print("Gerando visualizações para o período 1829-1839...")
    
    anos_validos = df_filtrado['ANO_CHEGADA'].dropna()
    if not anos_validos.empty:
        plt.figure(figsize=(12, 6))
        ano_inicio = 1829
        ano_fim = 1839
        bins = range(ano_inicio, ano_fim + 2)
        
        plt.hist(anos_validos, bins=bins, color='skyblue', edgecolor='black', align='left')
        plt.title('Número de Pessoas Chegando por Ano (1829-1839)')
        plt.xlabel('Ano')
        plt.ylabel('Total de Pessoas')
        plt.xticks(range(ano_inicio, ano_fim + 1))
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.savefig('chegadas_1829_1839.png')
        print("Gráfico 'chegadas_1829_1839.png' salvo.")

    idades_validas = df_filtrado[df_filtrado['IDADE'] > 0]['IDADE']
    if not idades_validas.empty:
        plt.figure(figsize=(10, 6))
        plt.hist(idades_validas, bins=range(0, 81, 2), color='lightgreen', edgecolor='black')
        plt.title('Distribuição de Idade dos Imigrantes (0 a 80 anos)')
        plt.xlabel('Idade')
        plt.ylabel('Frequência')
        plt.xlim(0, 80)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.savefig('visualizacao_idade_0_80.png')
        print("Gráfico 'visualizacao_idade_0_80.png' salvo.")


if __name__ == "__main__":
    caminho_csv = 'Luso.csv'
    
    df = carregar_e_tratar(caminho_csv)
    df_filtrado = filtrar_periodo(df)
    estats = calcular_estatisticas(df_filtrado)
    armazenar_no_banco(df_filtrado)
    gerar_graficos(df_filtrado)
    
    contagem_chegadas = df_filtrado['ANO_CHEGADA'].value_counts()
    ano_maior = contagem_chegadas.idxmax()
    total_maior = contagem_chegadas.max()
    ano_menor = contagem_chegadas.idxmin()
    total_menor = contagem_chegadas.min()
    
    idades = df_filtrado[df_filtrado['IDADE'] > 0]['IDADE']
    menor_idade = idades.min()
    maior_idade = idades.max()

    print("\nPipeline executado com sucesso!")
    print(f"Resumo do período 1829-1839:")
    print(f" - Total de pessoas: {len(df_filtrado)}")
    print(f" - Média de idade: {estats['media']:.2f}")
    print(f" - Ano com MAIOR número de chegadas: {int(ano_maior)} ({total_maior} pessoas)")
    print(f" - Ano com MENOR número de chegadas: {int(ano_menor)} ({total_menor} pessoas)")
    print(f" - Pessoa mais nova: {menor_idade} anos")
    print(f" - Pessoa mais velha: {maior_idade} anos")
