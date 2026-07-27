import pandas as pd
import requests
import os
from dotenv import load_dotenv
load_dotenv()

url = 'https://api.football-data.org/v4/competitions/WC/matches?season=2026'
headers = {
    'X-Auth-Token': os.getenv('API_KEY')
}

response = requests.get(url, headers=headers)
response.raise_for_status()

dados_json = response.json()
matches = dados_json.get('matches', [])

print(f"Partidas recebidas da API: {len(matches)}")

stages = {}
for m in matches:
    stage = m.get('stage', 'UNKNOWN')
    stages[stage] = stages.get(stage, 0) + 1

print("Fases encontradas:")
for stage, count in sorted(stages.items()):
    print(f"  {stage}: {count} partidas")

df = pd.DataFrame(matches)

print("=" * 60)
print("TÍTULO 1: CONSUMO DE DADOS - COPA DO MUNDO")
print("=" * 60)

# ============================================
# ETAPA 1: Limpar dados nulos ou inconsistentes
# ============================================
print("\n--- ETAPA 1: Limpeza de Dados ---")

print(f"Total de partidas antes da limpeza: {len(df)}")

# Filtrar apenas partidas finalizadas
df = df[df['status'] == 'FINISHED'].copy()
print(f"Partidas finalizadas: {len(df)}")

# Extrair placares da estrutura aninhada
df['homeScore'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('home') if isinstance(x, dict) else None)
df['awayScore'] = df['score'].apply(lambda x: x.get('fullTime', {}).get('away') if isinstance(x, dict) else None)

antes = len(df)
df = df.dropna(subset=['homeScore', 'awayScore'])
depois = len(df)
print(f"Partidas removidas por placar incompleto: {antes - depois}")

# Converter para inteiros
df['homeScore'] = df['homeScore'].astype(int)
df['awayScore'] = df['awayScore'].astype(int)

# Extrair nome das equipes
df['homeTeam'] = df['homeTeam'].apply(lambda x: x.get('name', 'Unknown') if isinstance(x, dict) else 'Unknown')
df['awayTeam'] = df['awayTeam'].apply(lambda x: x.get('name', 'Unknown') if isinstance(x, dict) else 'Unknown')

print(f"Partidas válidas após limpeza: {len(df)}")

# ============================================
# ETAPA 2: Calcular média de gols por partida
# ============================================
print("\n--- ETAPA 2: Média de Gols por Partida ---")

df['totalGoals'] = df['homeScore'] + df['awayScore']
media_gols = df['totalGoals'].mean()

print(f"Média de gols por partida: {media_gols:.2f}")
print(f"Total de gols marcados: {df['totalGoals'].sum()}")
print(f"Máximo de gols em uma partida: {df['totalGoals'].max()}")
print(f"Mínimo de gols em uma partida: {df['totalGoals'].min()}")

# ============================================
# ETAPA 3: Top 5 seleções com mais vitórias
# ============================================
print("\n--- ETAPA 3: Top 5 Seleções com Mais Vitórias ---")

# Criar DataFrame separado para vitórias em casa e fora
home_wins = df[df['homeScore'] > df['awayScore']]['homeTeam'].value_counts()
away_wins = df[df['awayScore'] > df['homeScore']]['awayTeam'].value_counts()

# Combinar vitórias de ambas as situações
all_wins = pd.concat([home_wins, away_wins]).groupby(level=0).sum()

# Ordenar por número de vitórias (decrescente)
all_wins = all_wins.sort_values(ascending=False)

# Top 5 seleções
top_5_vitorias = all_wins.head(5)

print("\nTop 5 Seleções com Mais Vitórias:")
print("-" * 40)
for i, (selecao, vitorias) in enumerate(top_5_vitorias.items(), 1):
    print(f"{i}. {selecao}: {vitorias} vitórias")

# ============================================
# RESUMO FINAL
# ============================================
print("\n" + "=" * 60)
print("RESUMO FINAL")
print("=" * 60)
print(f"Total de partidas analisadas: {len(df)}")
print(f"Média de gols por partida: {media_gols:.2f}")
print(f"\nTop 5 seleções com mais vitórias:")
for i, (selecao, vitorias) in enumerate(top_5_vitorias.items(), 1):
    print(f"  {i}. {selecao}: {vitorias} vitórias")

# Salvar dados limpos em CSV
df.to_csv('copa_dados_limpos.csv', index=False, encoding='utf-8-sig')
print("\nDados salvos em 'copa_dados_limpos.csv'")