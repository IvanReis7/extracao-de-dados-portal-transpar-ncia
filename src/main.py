from core.logger import get_logger
from repository.automatic_repository import AutomaticRepository
from core.settings import settings
from pages.coleta_page import ColetaPage
from seleniumbase import SB
from service.pandas_service import PandasService

logger = get_logger(__name__)


def main() -> None:
    automatic_repository = AutomaticRepository()
    logger.info("Application started")

    with SB(headless=settings.headless) as sb:
        try:
            sb.open(settings.site_url)
            logger.info("abrindo url: %s", settings.site_url)
        except Exception as e:
            logger.error("Falha ao abrir URL '%s': %s", settings.site_url, e)
            raise

        page = ColetaPage(sb, settings)
        resultado = page.process_page()

        if resultado == "sucesso":
            logger.info("coleta finalizada com sucesso")
            pandas_service = PandasService(settings)
            dados_tratados = pandas_service.process_data(page.arquivos_extraidos)

            for nome, df in dados_tratados.items():
                logger.info("'%s': %d linhas x %d colunas", nome, len(df), len(df.columns))
                df.to_csv(f"dados_extraidos/{nome}_tratado.csv", index=False, encoding="utf-8-sig")

            automatic_repository.save_dataframes(dados_tratados)
            logger.info("dados inseridos no MongoDB com sucesso")
        else:
            logger.error("coleta finalizada com falha: %s", resultado)


if __name__ == "__main__":
    main()
