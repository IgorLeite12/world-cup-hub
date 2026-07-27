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
    Servico para fazer scraping do ranking FIFA.
    Responsabilidade unica: extrair dados do site do FIFA.
    """

    def __init__(self):
        """Inicializa o servico"""
        self.url = RAKING_FIFA
        self.driver = None
        self._data: List[Dict] = None

    def SetUp(self) -> None:
        """Configura o WebDriver do Selenium"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-setuid-sandbox")

        self.driver = webdriver.Chrome(options=chrome_options)

    def _cleanup(self) -> None:
        """Fecha o driver"""
        if self.driver:
            self.driver.quit()

    def _find_expand_button(self) -> any:
        """
        Faz scroll automatico ate encontrar o botao 'Show full rankings'.

        Returns:
            Elemento do botao encontrado

        Raises:
            TimeoutException: Se o botao nao for encontrado apos scrollar
        """
        from selenium.common.exceptions import TimeoutException

        last_height = self.driver.execute_script("return document.body.scrollHeight")
        max_scrolls = 5
        scrolls = 0

        while scrolls < max_scrolls:
            scrolls += 1

            try:
                expand_btn = self.driver.find_element(
                    By.XPATH, "//button[@aria-label='Show full rankings']"
                )
                return expand_btn
            except:
                pass

            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(0.5)

            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        raise TimeoutException("Botao 'Show full rankings' nao encontrado apos scrollar toda a pagina")

    def fetch_ranking(self, top_n: int = 10) -> List[Dict]:
        """
        Busca o ranking FIFA do site.

        Args:
            top_n: Numero de posicoes para extrair (padrao 10). None = todas.

        Returns:
            Lista de dicionarios com dados do ranking
        """
        self.SetUp()

        try:
            self.driver.get(self.url)
            time.sleep(3)

            try:
                cookie_btn = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
                )
                cookie_btn.click()
                time.sleep(2)
            except:
                pass

            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "custom-rank-cell_rankNumber__RORLl"))
            )

            if top_n > 10:
                try:
                    expand_btn = self._find_expand_button()
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", expand_btn)
                    time.sleep(1)
                    expand_btn.click()
                    time.sleep(3)
                except:
                    pass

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
                        'Posicao': int(rank),
                        'Selecao': team,
                        'Pontos': float(points)
                    })

                except:
                    continue

            self._data = rankings
            return rankings

        finally:
            self._cleanup()

    def get_ranking(self) -> List[Dict]:
        """Obtem os dados do ranking em cache"""
        if self._data is None:
            self.fetch_ranking()
        return self._data

    def export_to_csv(self, filename: str = 'output/fifa_ranking.csv') -> None:
        """
        Exporta o ranking para CSV.

        Args:
            filename: Nome do arquivo de saida
        """
        if self._data is None:
            self.fetch_ranking()

        df = pd.DataFrame(self._data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')

    def get_top_teams(self, top_n: int = 10) -> pd.DataFrame:
        """
        Obtem as top N selecoes como DataFrame.

        Args:
            top_n: Numero de selecoes

        Returns:
            DataFrame com as top selecoes
        """
        if self._data is None:
            self.fetch_ranking(top_n)

        df = pd.DataFrame(self._data[:top_n])
        return df