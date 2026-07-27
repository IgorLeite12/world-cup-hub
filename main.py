import pandas as pd
from services.world_cup_service import WorldCupService
from services.fifa_ranking_service import FifaRankingService
from services.insert_database_service import InsertDatabaseService
from services.agent_service import AgentService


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


def task4_llm_analysis():
    """Tarefa 4: Integração com LLM (Groq API)"""
    print("=" * 60)
    print("TAREFA 4: ANALISE COM LLM (GROQ API)")
    print("=" * 60)

    agent = AgentService()
    db = InsertDatabaseService()

    cruzado = db.db.get_all_crossed_ranking()
    import pandas as pd
    df = pd.DataFrame(cruzado)
    df.columns = ['selecao', 'vitorias', 'pontuacao']
    top_3 = df.head(3).to_dict('records')

    print("\nTOP 3 SELEÇÕES PARA ANALISE:")
    print("-" * 50)
    for i, team in enumerate(top_3, 1):
        print(f"{i}. {team['selecao']}: {team['vitorias']} vitorias / {team['pontuacao']} pontos")

    print("\nEnviando para IA analisar...")
    analysis = agent.analyze_top_teams(top_3)
    print("Sucesso!")
    agent.save_analysis(analysis)
    print("\nAnalise salva em 'output/llm_analysis.txt'")


def main():
    """Função principal - executa todas as tarefas"""
    task1_world_cup()
    task2_fifa_ranking()
    task3_persistencia()
    task4_llm_analysis()
    print("\n" + "=" * 60)
    print("TODAS AS TAREFAS CONCLUÍDAS COM SUCESSO!")
    print("=" * 60)


if __name__ == "__main__":
    main()