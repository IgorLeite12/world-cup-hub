from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

from utils.urls import RAKING_FIFA


class FifaRankingService:
    """
    Serviço para fazer scraping do ranking FIFA.
    Responsabilidade única: extrair dados do site do FIFA.
    """

    def __init__(self):
        """Inicializa o serviço"""
        self.url = RAKING_FIFA
        self.driver = None
        self._data: List[Dict] = None

    def SetUp(self) -> None:
        """Configura o WebDriver do Selenium"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")

        self.driver = webdriver.Chrome(options=chrome_options)

    def _cleanup(self) -> None:
        """Fecha o driver"""
        if self.driver:
            self.driver.quit()

    def fetch_ranking(self, top_n: int = 10) -> List[Dict]:
        """
        Busca o ranking FIFA do site.

        Args:
            top_n: Número de posições para extrair

        Returns:
            Lista de dicionários com dados do ranking
        """
        self.SetUp()

        try:
            print(f"Acessando: {self.url}")
            self.driver.get(self.url)

            time.sleep(5)

            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "custom-rank-cell_rankNumber__RORLl"))
            )

            rankings = []

            rank_elements = self.driver.find_elements(By.CLASS_NAME, "custom-rank-cell_rankNumber__RORLl")
            team_elements = self.driver.find_elements(By.CLASS_NAME, "custom-team-cell_teamName__c_tEs")
            points_elements = self.driver.find_elements(By.CLASS_NAME, "custom-points-cell_points__Lt6_7")

            for i in range(min(top_n, len(rank_elements), len(team_elements), len(points_elements))):
                try:
                    rank = rank_elements[i].text.strip()
                    team = team_elements[i].text.strip()

                    points_span = points_elements[i].find_element(By.TAG_NAME, "span")
                    points = points_span.text.strip()

                    rankings.append({
                        'Posição': int(rank),
                        'Seleção': team,
                        'Pontos': points
                    })

                except Exception as e:
                    print(f"Erro ao extrair ranking {i+1}: {e}")
                    continue

            self._data = rankings
            print(f"Ranking extraído com sucesso! {len(rankings)} países")

            return rankings

        finally:
            self._cleanup()

    def get_ranking(self) -> List[Dict]:
        """Obtém os dados do ranking em cache"""
        if self._data is None:
            self.fetch_ranking()
        return self._data

    def export_to_csv(self, filename: str = 'output/fifa_ranking.csv') -> None:
        """
        Exporta o ranking para CSV.

        Args:
            filename: Nome do arquivo de saída
        """
        if self._data is None:
            self.fetch_ranking()

        df = pd.DataFrame(self._data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"Dados salvos em '{filename}'")

    def get_top_teams(self, top_n: int = 10) -> pd.DataFrame:
        """
        Obtém as top N seleções como DataFrame.

        Args:
            top_n: Número de seleções

        Returns:
            DataFrame com as top seleções
        """
        if self._data is None:
            self.fetch_ranking(top_n)

        df = pd.DataFrame(self._data[:top_n])
        return df