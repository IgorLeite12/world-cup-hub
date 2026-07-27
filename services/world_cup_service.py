import requests
import pandas as pd
from typing import Dict, Optional
import urllib3

# Desabilitar warning de validação de certificado SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from dotenv import load_dotenv
import os

load_dotenv()

from utils.urls import CUP_2026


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
        response = requests.get(url, headers=self.headers, verify=False)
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

        df = df[df['status'] == 'FINISHED'].copy()

        df['homeScore'] = df['score'].apply(
            lambda x: x.get('fullTime', {}).get('home')
            if isinstance(x, dict) else None
        )
        df['awayScore'] = df['score'].apply(
            lambda x: x.get('fullTime', {}).get('away')
            if isinstance(x, dict) else None
        )

        df = df.dropna(subset=['homeScore', 'awayScore'])

        df['homeScore'] = df['homeScore'].astype(int)
        df['awayScore'] = df['awayScore'].astype(int)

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

    @staticmethod
    def normalize_team_name(name: str) -> str:
        """
        Normaliza nomes de seleções para garantir match correto.

        Args:
            name: Nome original da seleção

        Returns:
            Nome normalizado
        """
        mappings = {
            'USA': 'United States',
            'US': 'United States',
            'UAE': 'United Arab Emirates',
            'Korea Republic': 'South Korea',
            'Congo DR': 'Democratic Republic of the Congo',
            'Tanzania': 'Tanzania United Republic',
        }
        return mappings.get(name, name)

    def get_all_team_stats(self) -> Dict[str, Dict[str, int]]:
        """
        Obtém estatísticas completas de TODAS as seleções na Copa.

        Returns:
            Dicionário {selecao: {'vitorias': int, 'gols': int}}
        """
        df = self.clean_data()

        stats = {}

        home_wins = df[df['homeScore'] > df['awayScore']]['homeTeam'].value_counts()
        away_wins = df[df['awayScore'] > df['homeScore']]['awayTeam'].value_counts()

        home_goals = df.groupby('homeTeam')['homeScore'].sum()
        away_goals = df.groupby('awayTeam')['awayScore'].sum()

        all_teams = set(home_wins.index) | set(away_wins.index) | set(home_goals.index) | set(away_goals.index)

        for team in all_teams:
            normalized = self.normalize_team_name(team)
            stats[normalized] = {
                'vitorias': int(home_wins.get(team, 0) + away_wins.get(team, 0)),
                'gols': int(home_goals.get(team, 0) + away_goals.get(team, 0))
            }

        return stats

    def export_to_csv(self, df: pd.DataFrame, filename: str) -> None:
        """
        Exporta DataFrame para arquivo CSV.

        Args:
            df: DataFrame para exportar
            filename: Nome do arquivo de saída
        """
        df.to_csv(filename, index=False, encoding='utf-8-sig')