# Extração de Dados — Portal da Transparência

Automação web que coleta dados de despesas do governo federal no Portal da Transparência, processa os arquivos com pandas e persiste no MongoDB.

## Stack

| Camada | Tecnologia |
|---|---|
| Automação web | SeleniumBase |
| Configuração | Pydantic Settings |
| Processamento | Pandas |
| Banco de dados | MongoDB (PyMongo) |
| Linguagem | Python 3.12+ |

## Fluxo

```
Portal da Transparência
        ↓ (SeleniumBase navega e baixa o ZIP)
downloaded_files/
        ↓ (extração do ZIP)
dados_extraidos/*.csv
        ↓ (PandasService: normaliza, converte, limpa)
dict[str, DataFrame]
        ↓ (AutomaticRepository: insert_many)
MongoDB
```

## Pré-requisitos

- Python 3.12+
- MongoDB rodando localmente (`mongodb://localhost:27017`) ou URI remota
- Google Chrome instalado

## Instalação

```bash
# Clonar o repositório
git clone <url-do-repositorio>
cd extracao-pandas-seleniumBase

# Criar e ativar ambiente virtual
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Instalar dependências
pip install -e .
```

## Configuração

Crie um arquivo `.env` na raiz do projeto com base no exemplo abaixo:

```env
# MongoDB
MONGODB_URI=mongodb://localhost:27017
MONGODB_DATABASE=automacao
MONGODB_COLLECTION=pandas_selenium

# Portal da Transparência
SITE_URL=https://portaldatransparencia.gov.br/download-de-dados/despesas

# Período de referência para download
ANO_REFERENCIA=2026
MES_REFERENCIA=02
DIA_REFERENCIA=01

# Configurações do bot
BOT_NAME=web-scraper
HEADLESS=false
```

> `HEADLESS=false` abre o browser visível — recomendado para validar o fluxo pela primeira vez.

## Como executar

```bash
cd src
python main.py
```

O bot irá:
1. Abrir o Portal da Transparência
2. Selecionar ano, mês e dia configurados no `.env`
3. Baixar o ZIP em `downloaded_files/`
4. Extrair os CSVs em `dados_extraidos/`
5. Processar e salvar cópias tratadas como `*_tratado.csv` em `dados_extraidos/`
6. Inserir os dados no MongoDB

## Estrutura do projeto

```
src/
├── main.py                        # Orquestrador principal
├── core/
│   ├── settings.py                # Variáveis de ambiente (pydantic-settings)
│   ├── logger.py                  # Logger com arquivo rotativo
│   └── constants.py               # Constantes de status
├── pages/
│   └── coleta_page.py             # Page Object — navegação e download
├── service/
│   └── pandas_service.py          # Leitura, normalização e limpeza dos CSVs
├── repository/
│   └── automatic_repository.py    # Persistência no MongoDB
├── database/
│   └── conection.py               # Conexão com MongoDB
└── models/
    └── automatic.py               # Modelos Pydantic
```

## Coleções criadas no MongoDB

Cada arquivo CSV extraído do ZIP gera uma coleção separada:

| Arquivo | Coleção MongoDB |
|---|---|
| `20260201_despesas_empenho.csv` | `despesas_empenho` |
| `20260201_despesas_itemempenho.csv` | `despesas_itemempenho` |

## Tratamento aplicado pelo pandas

- **Colunas:** remoção de acentos, lowercase, espaços substituídos por `_`
- **Valores monetários:** remove `.` de milhar, troca `,` por `.`, converte para `float`
- **Datas:** converte colunas com `"data"` no nome para `datetime`
- **Limpeza:** remove espaços extras em colunas de texto
- **MongoDB-safe:** `NaN` e `NaT` convertidos para `None` antes da inserção

## Logs

Os logs são gravados em `logs/app.log` (rotação automática a cada 5 MB, mantém 3 backups) e exibidos no terminal simultaneamente.
