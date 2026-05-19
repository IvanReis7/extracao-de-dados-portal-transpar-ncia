import pandas as pd
from core.logger import get_logger
from database.conection import get_database

logger = get_logger(__name__)

class AutomaticRepository:
    def __init__(self):
        self.db = get_database()
        logger.info("Initializing AutomaticRepository")

    def save_dataframes(self, dados: dict[str, pd.DataFrame]) -> None:
        for nome, df in dados.items():
            # "20260201_despesas_empenho" → "despesas_empenho"
            collection_name = nome.split("_", 1)[1] if "_" in nome else nome

            registros = df.where(pd.notna(df), other=None).to_dict("records")

            if not registros:
                logger.warning("nenhum registro para salvar em '%s'", collection_name)
                continue

            self.db[collection_name].insert_many(registros)
            logger.info(
                "inseridos %d registros na coleção '%s'", len(registros), collection_name
            )
