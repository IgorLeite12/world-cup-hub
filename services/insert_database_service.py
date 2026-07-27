"""
Serviço para orquestrar a Tarefa 3: Persistência e Cruzamento de Dados.
"""

import pandas as pd
from services.world_cup_service import WorldCupService
from services.fifa_ranking_service import FifaRankingService
from services.database_service import DatabaseService


class InsertDatabaseService:
    """
    Orquestrador da Tarefa 3: Persistência SQL.

    Responsabilidades:
    - Coordenar coleta de dados da Copa e Ranking FIFA
    - Inserir dados no PostgreSQL com idempotência
    - Gerar relatório cruzado e exportar CSV
    """

    def __init__(self):
        """Inicializa os serviços necessários"""
        self.db = DatabaseService()
        self.world_cup = WorldCupService()
        self.fifa = FifaRankingService()

    def execute(self, top_n_copa: int = 10, top_n_ranking: int = 50) -> pd.DataFrame:
        """
        Executa toda a pipeline da Tarefa 3.

        Args:
            top_n_copa: Número de seleções da Copa para incluir
            top_n_ranking: Número de seleções do Ranking para incluir

        Returns:
            DataFrame com dados cruzados
        """
        self.db.create_table()

        self.world_cup.fetch_matches()
        self.world_cup.clean_data()
        top_teams = self.world_cup.get_top_teams_by_wins(top_n=top_n_copa)

        wins_dict = {}
        for _, row in top_teams.iterrows():
            wins_dict[row['Seleção']] = row['Vitórias']

        ranking = self.fifa.fetch_ranking(top_n=top_n_ranking)

        ranking_dict = {}
        for item in ranking:
            ranking_dict[item['Selecao']] = float(item['Pontos'])

        all_selections = set(wins_dict.keys()) | set(ranking_dict.keys())

        for selecao in all_selections:
            vitorias = wins_dict.get(selecao)
            pontos = ranking_dict.get(selecao)
            self.db.upsert_ranking(selecao, vitorias, pontos)

        cruzado = self.db.get_all_crossed_ranking()
        df_cruzado = pd.DataFrame(cruzado)
        df_cruzado.columns = ['Selecao', 'Vitorias Copa', 'Pontuacao Ranking']

        df_cruzado.to_csv('output/ranking_cruzado.csv', index=False, encoding='utf-8-sig')

        return df_cruzado