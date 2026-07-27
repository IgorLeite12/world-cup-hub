import requests
import pandas as pd
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import os

load_dotenv()

from utils.urls_api import CUP_2026


class WorldCupService:
    """
    Serviço para processamento de dados da Copa do Mundo.
    Responsabilidade única: lidar com lógica de dados da Copa.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Inicializa o serviço com a chave da API.

        Args:
            api_key: Chave da API Football Data (padrão: variável de ambiente)
        """
        self.api_key = api_key or os.getenv('API_KEY')
        if not self.api_key:
            raise ValueError("API_KEY é necessária")

        self.base_url = CUP_2026
        self.headers = {'X-Auth-Token': self.api_key}
        self._matches_df: Optional[pd.DataFrame] = None

    def fetch_matches(self, season: int = 2026) -> pd.DataFrame:
        """
        Busca partidas da API e armazena como DataFrame.

        Args:
            season: Ano da temporada

        Returns:
            DataFrame com todas as partidas
        """
        url = f"{self.base_url.split('?')[0]}?season={season}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()

        data = response.json()
        matches = data.get('matches', [])

        self._matches_df = pd.DataFrame(matches)
        return self._matches_df

    def get_matches_df(self) -> pd.DataFrame:
        """Obtém o DataFrame de partidas em cache"""
        if self._matches_df is None:
            self.fetch_matches()
        return self._matches_df

    def clean_data(self) -> pd.DataFrame:
        """
        Limpa e prepara os dados das partidas.

        Returns:
            DataFrame limpo com campos extraídos
        """
        df = self.get_matches_df().copy()

        # Filtrar apenas partidas finalizadas
        df = df[df['status'] == 'FINISHED'].copy()

        # Extrair placares da estrutura aninhada
        df['homeScore'] = df['score'].apply(
            lambda x: x.get('fullTime', {}).get('home')
            if isinstance(x, dict) else None
        )
        df['awayScore'] = df['score'].apply(
            lambda x: x.get('fullTime', {}).get('away')
            if isinstance(x, dict) else None
        )

        # Remover partidas incompletas
        df = df.dropna(subset=['homeScore', 'awayScore'])

        # Converter para inteiros
        df['homeScore'] = df['homeScore'].astype(int)
        df['awayScore'] = df['awayScore'].astype(int)

        # Extrair nomes das equipes
        df['homeTeam'] = df['homeTeam'].apply(
            lambda x: x.get('name', 'Unknown')
            if isinstance(x, dict) else 'Unknown'
        )
        df['awayTeam'] = df['awayTeam'].apply(
            lambda x: x.get('name', 'Unknown')
            if isinstance(x, dict) else 'Unknown'
        )

        return df

    def calculate_average_goals(self) -> Dict[str, float]:
        """
        Calcula estatísticas de média de gols.

        Returns:
            Dicionário com média, total, máximo e mínimo de gols
        """
        df = self.clean_data()
        df['totalGoals'] = df['homeScore'] + df['awayScore']

        return {
            'average': df['totalGoals'].mean(),
            'total': int(df['totalGoals'].sum()),
            'max': int(df['totalGoals'].max()),
            'min': int(df['totalGoals'].min())
        }

    def get_top_teams_by_wins(self, top_n: int = 5) -> pd.DataFrame:
        """
        Obtém as Top N seleções com mais vitórias.

        Args:
            top_n: Número de seleções para retornar

        Returns:
            DataFrame com as top seleções e suas contagens de vitórias
        """
        df = self.clean_data()

        home_wins = df[df['homeScore'] > df['awayScore']]['homeTeam'].value_counts()
        away_wins = df[df['awayScore'] > df['homeScore']]['awayTeam'].value_counts()

        all_wins = pd.concat([home_wins, away_wins]).groupby(level=0).sum()
        all_wins = all_wins.sort_values(ascending=False)

        top_teams = all_wins.head(top_n)
        return pd.DataFrame({
            'Seleção': top_teams.index,
            'Vitórias': top_teams.values
        }).reset_index(drop=True)

    def export_to_csv(self, df: pd.DataFrame, filename: str) -> None:
        """
        Exporta DataFrame para arquivo CSV.

        Args:
            df: DataFrame para exportar
            filename: Nome do arquivo de saída
        """
        df.to_csv(filename, index=False, encoding='utf-8-sig')