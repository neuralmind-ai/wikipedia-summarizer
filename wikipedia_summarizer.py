#!/usr/bin/env python3
"""
Script para resumir artigos do Wikipedia usando Google Gemini API.
Uso: python wikipedia_summarizer.py <URL_DO_WIKIPEDIA>
"""

import sys
import argparse
import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
import os
import urllib.parse


def get_wikipedia_content(url):
    """
    Extrai o conteúdo de texto de uma página do Wikipedia.
    """
    try:
        # Headers para evitar bloqueio 403
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        if '/wiki/' in url:
            # Extrai o domínio e título da URL
            parsed_url = urllib.parse.urlparse(url)
            domain = parsed_url.netloc  # ex: en.wikipedia.org ou pt.wikipedia.org
            title = urllib.parse.unquote(parsed_url.path.split('/wiki/')[-1])
            
            # Tenta primeiro a API REST do Wikipedia
            api_base = f"https://{domain}/api/rest_v1"
            api_url = f"{api_base}/page/summary/{title}"
            
            try:
                response = requests.get(api_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    extract = data.get('extract', '')
                    if extract:
                        return extract
            except Exception:
                pass  # Se a API falhar, tenta scraping HTML
            
            # Se a API falhar ou não retornar conteúdo suficiente, faz scraping HTML
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove elementos indesejados
            for element in soup.find_all(['script', 'style', 'nav', 'header', 'footer', 'aside', 'table']):
                element.decompose()
            
            # Extrai o conteúdo principal
            content_div = soup.find('div', {'id': 'mw-content-text'})
            if content_div:
                # Remove referências e notas
                for element in content_div.find_all(['sup', 'span', 'div'], class_=['reference', 'mw-references-wrap', 'mw-editsection']):
                    element.decompose()
                
                # Remove links de edição
                for element in content_div.find_all('span', class_='mw-editsection'):
                    element.decompose()
                
                paragraphs = content_div.find_all('p')
                text = '\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                
                # Limita o tamanho do texto para evitar problemas com tokens
                if len(text) > 8000:
                    text = text[:8000] + "..."
                
                return text
        
        return None
    except Exception as e:
        print(f"Erro ao obter conteúdo do Wikipedia: {e}", file=sys.stderr)
        return None


def summarize_with_gemini(text, api_key=None):
    """
    Gera um resumo do texto usando Google Gemini API.
    """
    try:
        # Tenta obter a API key do ambiente ou usar a fornecida
        if api_key is None:
            api_key = os.getenv('GEMINI_API_KEY')
        
        if not api_key:
            raise ValueError(
                "API key do Gemini não encontrada. "
                "Defina a variável de ambiente GEMINI_API_KEY ou passe como argumento."
            )
        
        # Configura o Gemini
        genai.configure(api_key=api_key)
        
        # Tenta usar modelos mais recentes primeiro
        model_names = [
            'gemini-2.5-flash',
            'gemini-flash-latest',
            'gemini-2.0-flash',
            'gemini-pro-latest',
            'gemini-1.5-flash',
            'gemini-1.5-pro'
        ]
        
        model = None
        for name in model_names:
            try:
                model = genai.GenerativeModel(name)
                break
            except Exception:
                continue
        
        if model is None:
            raise ValueError("Não foi possível encontrar um modelo válido")
        
        # Cria o prompt para resumo
        prompt = f"""Por favor, gere um resumo conciso e informativo do seguinte texto do Wikipedia. 
O resumo deve ser em português e destacar os pontos principais.

Texto:
{text}

Resumo:"""
        
        # Gera o resumo
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        print(f"Erro ao gerar resumo com Gemini: {e}", file=sys.stderr)
        return None


def main():
    parser = argparse.ArgumentParser(
        description='Resume artigos do Wikipedia usando Google Gemini API',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python wikipedia_summarizer.py https://pt.wikipedia.org/wiki/Python
  python wikipedia_summarizer.py https://en.wikipedia.org/wiki/Artificial_intelligence --api-key YOUR_KEY
  GEMINI_API_KEY=your_key python wikipedia_summarizer.py <URL>
        """
    )
    
    parser.add_argument(
        'url',
        help='URL do artigo do Wikipedia para resumir'
    )
    
    parser.add_argument(
        '--api-key',
        dest='api_key',
        help='API key do Google Gemini (ou defina GEMINI_API_KEY como variável de ambiente)'
    )
    
    args = parser.parse_args()
    
    # Valida a URL
    if 'wikipedia.org' not in args.url:
        print("Erro: A URL deve ser de uma página do Wikipedia.", file=sys.stderr)
        sys.exit(1)
    
    print("Obtendo conteúdo do Wikipedia...", file=sys.stderr)
    content = get_wikipedia_content(args.url)
    
    if not content:
        print("Erro: Não foi possível obter o conteúdo da página.", file=sys.stderr)
        sys.exit(1)
    
    if len(content) < 100:
        print("Aviso: O conteúdo obtido parece muito curto.", file=sys.stderr)
    
    print("Gerando resumo com Gemini...", file=sys.stderr)
    summary = summarize_with_gemini(content, args.api_key)
    
    if not summary:
        print("Erro: Não foi possível gerar o resumo.", file=sys.stderr)
        sys.exit(1)
    
    # Mostra o resumo no terminal
    print("\n" + "="*70)
    print("RESUMO")
    print("="*70)
    print(summary)
    print("="*70)


if __name__ == '__main__':
    main()
