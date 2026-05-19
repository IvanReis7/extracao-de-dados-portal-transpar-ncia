from seleniumbase import SB
from core.logger import get_logger
from core.settings import Settings
import os
import zipfile
from time import sleep
from pathlib import Path
import shutil


logger = get_logger(__name__)


class ColetaPage:
    SEL_LINK_LOGIN = "a[href='/login']"
    SEL_INPUT_EMAIL = "input[name='email']"
    SEL_INPUT_PASSWORD = "input[name='password']"
    SEL_BTN_SUBMIT = "button[type='submit']"
    SEL_LINK_RELEASE = "a.documents.recebeImagem"

    def __init__(self, sb: SB, settings: Settings):
        self.sb = sb
        self.settings = settings
        logger.info("inicializando ColetaPage")

    def _login(self) -> None:
        logger.info("realizando login")
        self.sb.wait_for_element_visible(self.SEL_LINK_LOGIN, timeout=10)
        self.sb.click(self.SEL_LINK_LOGIN)
        self.sb.wait_for_element_visible(self.SEL_INPUT_EMAIL, timeout=10)
        self.sb.type(self.SEL_INPUT_EMAIL, self.settings.site_username)
        self.sb.type(self.SEL_INPUT_PASSWORD, self.settings.site_password)
        self.sb.click(self.SEL_BTN_SUBMIT)
        self.sb.wait_for_ready_state_complete()
        logger.info("login realizado com sucesso")

    def process_page(self) -> str:
        logger.info("processando página de coleta")
        self.arquivos_extraidos: list[Path] = []
        try:
            self.sb.wait_for_ready_state_complete()
            self.selecionar_ano()
            self.selecionar_mes()
            self.selecionar_dia()
            
            pasta_de_download = Path("downloaded_files")
            if pasta_de_download.exists():
                shutil.rmtree(pasta_de_download)
            pasta_de_download.mkdir()

            self.executar_download()
            logger.info("processando download")

            arquivos_baixados = self.esperar_download(pasta_de_download)
            self.arquivos_extraidos = self.extrair_arquivos(arquivos_baixados, pasta_de_download)
            logger.info("arquivos extraídos: %s", [p.name for p in self.arquivos_extraidos])
            return "sucesso"
        except Exception as e:
            logger.error("erro ao processar página de coleta: %s", e)
            return f"erro_{type(e).__name__}"

    def selecionar_ano(self):
        self.sb.select_option_by_value("#links-anos", self.settings.ano_referencia)
        logger.info("ano selecionado: %s", self.settings.ano_referencia)

    def selecionar_mes(self):
        self.sb.select_option_by_value("#links-meses", self.settings.mes_referencia)
        logger.info("mes selecionado: %s", self.settings.mes_referencia)

    def selecionar_dia(self):
        self.sb.select_option_by_value("#links-dias", self.settings.dia_referencia)
        logger.info("dia selecionado: %s", self.settings.dia_referencia)

    def executar_download(self):
        try:
            self.sb.click("//a[.//button[text()='Baixar']]")
            logger.info("iniciando o download")
        except Exception as e:
            logger.error("erro ao iniciar o download: %s", e)

    def esperar_download(self, pasta, timeout=60):
        for _ in range(timeout):
            arquivos = os.listdir(pasta)

            # ignora arquivos temporários
            arquivos_validos = [
                f
                for f in arquivos
                if not f.endswith(".tmp") and not f.endswith(".crdownload")
            ]

            if arquivos_validos:
                return arquivos_validos

            sleep(1)

        raise TimeoutError("Download não finalizou a tempo")

    def extrair_arquivos(self, arquivos, pasta):
        pasta_destino = Path("dados_extraidos")
        if pasta_destino.exists():
            shutil.rmtree(pasta_destino)
        pasta_destino.mkdir()

        for arquivo in arquivos:
            caminho_zip = os.path.join(pasta, arquivo)

            if arquivo.endswith(".zip"):
                with zipfile.ZipFile(caminho_zip, "r") as zip_ref:
                    zip_ref.extractall(pasta_destino)

        return list(pasta_destino.iterdir())
