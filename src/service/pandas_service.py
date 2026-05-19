from core.logger import get_logger
from repository.automatic_repository import AutomaticRepository
from core.settings import settings
from time import sleep, time
import pandas as pd
from pathlib import Path
from unidecode import unidecode

logger = get_logger(__name__)


class PandasService:
    def __init__(self, settings):
        self.settings = settings

    def process_data(self, arquivos_extraidos: list[Path]) -> dict[str, pd.DataFrame]:
        logger.info(f"recebidos {len(arquivos_extraidos)} arquivos")
        resultados: dict[str, pd.DataFrame] = {}

        for arquivo in arquivos_extraidos:
            arquivo_path = Path(arquivo)
            try:
                df = self._ler(arquivo_path)
                logger.info(
                    f"{arquivo.name}: {len(df):,} linhas, {len(df.columns)} colunas"
                )
                logger.info(f"  colunas: {df.columns.tolist()[:5]}...")
                self._normalizar_colunas(df)
                logger.info(f"  colunas normalizadas: {df.columns.tolist()[:5]}...")
                self._converter_valores(df)
                logger.info(f"  colunas convertidas: {df.columns.tolist()[:5]}...")
                self._converter_datas(df)
                logger.info(f"  colunas de data convertidas: {df.columns.tolist()[:5]}...")
                self._limpar(df)
                logger.info(f"  dados limpos: {len(df):,} linhas, {len(df.columns)} colunas")
                chave = arquivo_path.stem.lower()
                resultados[chave] = df
                logger.info(f"processado arquivo '{arquivo.name}' com sucesso")

            except Exception as e:
                logger.error(f"Erro ao processar arquivo '{arquivo.name}': {e}")
                continue

        logger.info(f"finalizado: {len(resultados)}/{len(arquivos_extraidos)} arquivos OK")
        return resultados

    def _ler(self, arquivo: Path) -> pd.DataFrame:
        return pd.read_csv(
            arquivo,
            sep=";",
            encoding="latin-1",
            dtype=str,
        )

    def _normalizar_colunas(self, df: pd.DataFrame) -> pd.DataFrame:
        df.columns = (
            df.columns.map(unidecode)
            .str.strip()
            .str.lower()
            .str.replace(" ", "_", regex=False)
            .str.replace("/", "_", regex=False)
            .str.replace("(", "", regex=False)
            .str.replace(")", "", regex=False)
        )
        return df
    
    def _converter_valores(self,df: pd.DataFrame) -> pd.DataFrame:
        colunas_valor = [c for c in df.columns if "valor" in c]
        logger.info(f"colunas de valor identificadas: {colunas_valor}")
        for coluna in colunas_valor:
            df[coluna] = (
                df[coluna]
                .str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False)
                .pipe(pd.to_numeric, errors="coerce")
            )
        return df
    
    def _converter_datas(self, df: pd.DataFrame) -> pd.DataFrame:
        colunas = [c for c in df.columns if "data" in c]
        logger.info(f"colunas de data identificadas: {colunas}")
        for coluna in colunas:
            df[coluna] = pd.to_datetime(df[coluna], errors="coerce", dayfirst=True)
        return df
    
    def _limpar(self, df: pd.DataFrame) -> pd.DataFrame:
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].str.strip()

        df.dropna(how="all")
        df.drop_duplicates()
        return df
    