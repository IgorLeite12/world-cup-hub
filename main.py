import pandas as pd
from services.world_cup_service import WorldCupService
from services.fifa_ranking_service import FifaRankingService
from services.insert_database_service import InsertDatabaseService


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
        'Metrica': ['Media de Gols por Partida', 'Top 1', 'Top 2', 'Top 3', 'Top 4', 'Top 5'],
        'Valor': [
            f"{stats['average']:.2f}",
            f"{top_teams.iloc[0]['Seleção']} ({top_teams.iloc[0]['Vitórias']} vitorias)",
            f"{top_teams.iloc[1]['Seleção']} ({top_teams.iloc[1]['Vitórias']} vitorias)",
            f"{top_teams.iloc[2]['Seleção']} ({top_teams.iloc[2]['Vitórias']} vitorias)",
            f"{top_teams.iloc[3]['Seleção']} ({top_teams.iloc[3]['Vitórias']} vitorias)",
            f"{top_teams.iloc[4]['Seleção']} ({top_teams.iloc[4]['Vitórias']} vitorias)"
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
    service.fetch_ranking(top_n=10)
    service.export_to_csv('output/fifa_ranking.csv')


def task3_persistencia():
    """Tarefa 3: Persistência e Cruzamento de Dados em PostgreSQL"""
    service = InsertDatabaseService()
    service.execute()


def main():
    """Função principal - executa todas as tarefas"""
    task1_world_cup()
    task2_fifa_ranking()
    task3_persistencia()
    print("\n" + "=" * 60)
    print("TODAS AS TAREFAS CONCLUÍDAS COM SUCESSO!")
    print("=" * 60)


if __name__ == "__main__":
    main()