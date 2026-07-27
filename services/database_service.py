import psycopg2
from typing import List, Dict, Optional
from contextlib import contextmanager
import os


class DatabaseService:
    """
    Servico para operacoes de banco de dados PostgreSQL.
    Responsabilidade unica: gerenciar persistencia de dados.
    """

    def __init__(self):
        """Inicializa o servico de banco de dados"""
        self.db_name = os.getenv('POSTGRES_DB') or 'worldcup_db'
        self.user = os.getenv('POSTGRES_USER') or 'postgres'
        self.password = os.getenv('POSTGRES_PASSWORD') or 'postgres'
        self.host = os.getenv('POSTGRES_HOST') or 'localhost'
        self.port = os.getenv('POSTGRES_PORT') or '5432'

    def get_connection_string(self) -> str:
        """Retorna string de conexao"""
        return f"dbname={self.db_name} user={self.user} password={self.password} host={self.host} port={self.port}"

    @contextmanager
    def get_connection(self):
        """Context manager para conexao com o banco de dados"""
        conn = psycopg2.connect(self.get_connection_string())
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def create_table(self) -> None:
        """Cria a tabela de ranking cruzado se nao existir"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ranking_cruzado (
                    id SERIAL PRIMARY KEY,
                    selecao VARCHAR(100) UNIQUE NOT NULL,
                    vitorias_copa INTEGER,
                    pontuacao_ranking REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def truncate_table(self) -> None:
        """Remove todos os registros da tabela (para recarga limpa)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("TRUNCATE TABLE ranking_cruzado RESTART IDENTITY")

    def upsert_ranking(self, selecao: str, vitorias_copa: Optional[int] = None,
                       pontuacao_ranking: Optional[float] = None) -> None:
        """
        Insere ou atualiza ranking cruzado (UPSERT - idempotente).

        Args:
            selecao: Nome da selecao
            vitorias_copa: Numero de vitorias na Copa (opcional, NULL se nao existir)
            pontuacao_ranking: Puntuacao no ranking FIFA (opcional)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM ranking_cruzado WHERE selecao = %s", (selecao,))
            exists = cursor.fetchone()

            if exists:
                updates = []
                values = []

                if vitorias_copa is not None:
                    updates.append("vitorias_copa = %s")
                    values.append(vitorias_copa)
                if pontuacao_ranking is not None:
                    updates.append("pontuacao_ranking = %s")
                    values.append(pontuacao_ranking)

                if updates:
                    updates.append("updated_at = CURRENT_TIMESTAMP")
                    values.append(selecao)
                    query = f"""
                        UPDATE ranking_cruzado
                        SET {', '.join(updates)}
                        WHERE selecao = %s
                    """
                    cursor.execute(query, tuple(values))
            else:
                cursor.execute("""
                    INSERT INTO ranking_cruzado (selecao, vitorias_copa, pontuacao_ranking)
                    VALUES (%s, %s, %s)
                """, (selecao, vitorias_copa, pontuacao_ranking))

    def get_all_crossed_ranking(self) -> List[Dict]:
        """
        Obtém o ranking cruzado completo (apenas times com ranking FIFA).

        Returns:
            Lista de dicionarios com dados cruzados
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT selecao, vitorias_copa, pontuacao_ranking
                FROM ranking_cruzado
                WHERE pontuacao_ranking IS NOT NULL
                ORDER BY pontuacao_ranking DESC
            """)

            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]