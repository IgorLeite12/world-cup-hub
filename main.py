import pandas as pd
from services.world_cup_service import WorldCupService


def main():
    """Função principal - ponto de entrada da aplicação"""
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
    result.to_csv('result_world_cup_2026.csv', index=False, encoding='utf-8-sig')
    print("Dados salvos em 'result_world_cup_2026.csv'")


if __name__ == "__main__":
    main()