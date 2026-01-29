# Wikipedia Summarizer

Script Python que resume artigos do Wikipedia usando a API do Google Gemini.

## Instalação

1. Crie e ative um ambiente virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure sua API key do Gemini:
```bash
export GEMINI_API_KEY="sua_api_key_aqui"
```

Ou obtenha uma API key em: https://makersuite.google.com/app/apikey

## Uso

Certifique-se de que o ambiente virtual está ativado, depois execute:

```bash
python wikipedia_summarizer.py <URL_DO_WIKIPEDIA>
```

### Exemplos

```bash
# Com variável de ambiente
python wikipedia_summarizer.py https://pt.wikipedia.org/wiki/Python

# Com API key como argumento
python wikipedia_summarizer.py https://pt.wikipedia.org/wiki/Python --api-key SUA_API_KEY
```

## Requisitos

- Python 3.7+
- API key do Google Gemini
- Conexão com a internet
