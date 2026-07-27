import pandas as pd
from services.world_cup_service import WorldCupService
from services.fifa_ranking_service import FifaRankingService


def task1_world_cup():
    """Tarefa 1: Análise da Copa do Mundo"""
    print("=" * 60)
    print("TAREFA 1: CONSUMO DE DADOS - COPA DO MUNDO 2026")
    print("=" * 60)

    service = WorldCupService()

    service.fetch_matches()
    before = len(service.get_matches_df())
    df = service.clean_data()
    print(f"Limpeza: {before - len(df)} partida(s) removida(s) por placar incompleto")

    stats = service.calculate_average_goals()
    top_teams = service.get_top_teams_by_wins(top_n=5)

    result = pd.DataFrame({
        'Metrica': ['Média de Gols por Partida', 'Top 1', 'Top 2', 'Top 3', 'Top 4', 'Top 5'],
        'Valor': [
            f"{stats['average']:.2f}",
            f"{top_teams.iloc[0]['Seleção']} ({top_teams.iloc[0]['Vitórias']} vitórias)",
            f"{top_teams.iloc[1]['Seleção']} ({top_teams.iloc[1]['Vitórias']} vitórias)",
            f"{top_teams.iloc[2]['Seleção']} ({top_teams.iloc[2]['Vitórias']} vitórias)",
            f"{top_teams.iloc[3]['Seleção']} ({top_teams.iloc[3]['Vitórias']} vitórias)",
            f"{top_teams.iloc[4]['Seleção']} ({top_teams.iloc[4]['Vitórias']} vitórias)"
        ]
    })
    result.to_csv('output/result_world_cup_2026.csv', index=False, encoding='utf-8-sig')
    print("Dados salvos em 'output/result_world_cup_2026.csv'\n")


def task2_fifa_ranking():
    """Tarefa 2: Web Scraping do Ranking FIFA"""
    print("=" * 60)
    print("TAREFA 2: WEB SCRAPING - RANKING FIFA")
    print("=" * 60)

    service = FifaRankingService()

    print("Acessando site do FIFA...")
    service.export_to_csv('output/fifa_ranking.csv')

def main():
    """Função principal - executa ambas as tarefas"""
    task1_world_cup()
    task2_fifa_ranking()
    print("Todas as tarefas concluídas com sucesso!")


if __name__ == "__main__":
    main()