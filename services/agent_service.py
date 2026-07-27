"""
Servico para interacao com LLM via Groq API.
Responsabilidade unica: gerar insights usando IA.
"""

import os
from typing import List, Dict
from groq import Groq


class AgentService:
    """
    Servico de integracao com LLM (Groq API).
    """

    def __init__(self):
        """Inicializa o cliente Groq"""
        api_key = os.getenv('GROQ_API_KEY')
        if not api_key:
            raise ValueError("GROQ_API_KEY precisa estar definida no .env")

        self.client = Groq(api_key=api_key)
        self.model = os.getenv('GROQ_MODEL')

    def analyze_top_teams(self, teams: List[Dict]) -> str:
        """
        Envia dados das 3 melhores selecoes para a IA analisar.

        Args:
            teams: Lista com dicionarios contendo selecao, vitorias e pontuacao

        Returns:
            Analise gerada pela IA
        """
        if len(teams) < 3:
            raise ValueError("Precisa de pelo menos 3 times para analise")

        top_3 = teams[:3]

        prompt = f"""
        Com base nos dados históricos da Copa do Mundo 2026, analise as 3 melhores selecoes:

        {self._format_teams(top_3)}

        Gere um paragrafo curto (ate 100 palavras) justificando qual delas tem mais chances
        de vencer a proxima edicao, considerando:
        - Numero de vitorias na copa
        - Pontuacao no ranking FIFA
        - Desempenho historico

        Seja objetivo e direto.
        """

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "Voce e um especialista em analise de futebol e Copas do Mundo."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.7,
                max_tokens=500
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"Erro ao gerar analise: {str(e)}"

    @staticmethod
    def _format_teams(teams: List[Dict]) -> str:
        """Formata lista de times para o prompt"""
        lines = []
        for i, team in enumerate(teams, 1):
            lines.append(
                f"{i}. {team['selecao']} - "
                f"{team['vitorias']} vitorias na Copa, "
                f"{team['pontuacao']} pontos no Ranking FIFA"
            )
        return "\n".join(lines)

    def save_analysis(self, analysis: str, filename: str = 'output/llm_analysis.txt') -> None:
        """
        Salva a analise em arquivo TXT.

        Args:
            analysis: Texto da analise
            filename: Nome do arquivo de saida
        """
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("ANALISE - COPA DO MUNDO 2026 (IA - Groq API)\n")
            f.write("=" * 60 + "\n\n")
            f.write(analysis)
            f.write("\n\n" + "=" * 60 + "\n")
            f.write(f"Gerado em: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")