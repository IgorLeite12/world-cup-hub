"""
Servico para orquestrar a Tarefa 3: Persistencia e Cruzamento de Dados.
"""

import pandas as pd
from services.world_cup_service import WorldCupService
from services.fifa_ranking_service import FifaRankingService
from services.database_service import DatabaseService


class InsertDatabaseService:
    """
    Orquestrador da Tarefa 3: Persistencia SQL.

    Responsabilidades:
    - Persistir APENAS times que jogaram a Copa (48 selecoes)
    - Enriquecer com pontuacao do Ranking FIFA quando disponivel
    - Gerar relatorio cruzado e exportar CSV
    """

    def __init__(self):
        """Inicializa os servicos necessarios"""
        self.db = DatabaseService()
        self.world_cup = WorldCupService()
        self.fifa = FifaRankingService()

    def execute(self) -> pd.DataFrame:
        """
        Executa toda a pipeline da Tarefa 3.

        Returns:
            DataFrame com dados cruzados (apenas times da Copa)
        """
        self.db.create_table()

        self.db.truncate_table()

        self.world_cup.fetch_matches()
        self.world_cup.clean_data()

        cup_stats = self.world_cup.get_all_team_stats()

        ranking = self.fifa.fetch_ranking(top_n=211)
        ranking_dict = {item['Selecao']: float(item['Pontos']) for item in ranking}

        print(f"\nProcessando {len(cup_stats)} selecoes da Copa...")

        for selecao, stats in cup_stats.items():
            vitorias = stats.get('vitorias')

            pontos = ranking_dict.get(selecao)
            if pontos is None:
                normalized = self.world_cup.normalize_team_name(selecao)
                pontos = ranking_dict.get(normalized)

            self.db.upsert_ranking(selecao, vitorias, pontos)

        cruzado = self.db.get_all_crossed_ranking()
        df_cruzado = pd.DataFrame(cruzado)
        df_cruzado.columns = ['Selecao', 'Vitorias Copa', 'Pontuacao Ranking']

        return df_cruzado