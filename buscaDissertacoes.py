import requests
import json
import pandas as pd
import time
import re # Biblioteca para limpar textos complexos

# Configurações
COLLECTION_ID = "4a5c6978-757d-4a70-9a92-50c2109c01fc"
BASE_URL = "https://repositorio.ufla.br/server/api/discover/search/objects"
ANO_MINIMO = 2019 

def limpar_texto(texto):
    """Remove quebras de linha, tabulações e espaços duplos que quebram o CSV."""
    if not isinstance(texto, str):
        return ""
    # Substitui quebras de linha e tabulações por um espaço simples
    texto_limpo = re.sub(r'[\r\n\t]+', ' ', texto)
    # Remove espaços duplos
    texto_limpo = re.sub(r'\s{2,}', ' ', texto_limpo)
    return texto_limpo.strip()

def get_metadata_value(metadata_dict, field):
    if field in metadata_dict and len(metadata_dict[field]) > 0:
        return limpar_texto(metadata_dict[field][0].get("value", ""))
    return ""

def get_metadata_values(metadata_dict, field):
    if field in metadata_dict:
        valores = [limpar_texto(item.get("value", "")) for item in metadata_dict[field]]
        return ", ".join(valores)
    return ""

def buscar_todas_dissertacoes_recentes():
    page = 0
    size = 20
    resultados_finais = []
    uuids_processados = set()

    print(f"🚀 Iniciando extração de TODAS as dissertações a partir de {ANO_MINIMO}...\n")
    
    while True:
        url = f"{BASE_URL}?scope={COLLECTION_ID}&page={page}&size={size}"
        
        try:
            response = requests.get(url, headers={"Accept": "application/json"})
            data = response.json()
            
            search_results = data.get("_embedded", {}).get("searchResult", {}).get("_embedded", {}).get("objects", [])
            
            if not search_results:
                break
                
            for obj in search_results:
                item = obj["_embedded"]["indexableObject"]
                uuid = item.get("uuid")
                
                if uuid not in uuids_processados:
                    metadata = item.get("metadata", {})
                    
                    data_publicacao = get_metadata_value(metadata, "dc.date.issued")
                    
                    try:
                        ano_publicacao = int(data_publicacao[:4])
                    except ValueError:
                        ano_publicacao = 0 
                    
                    if ano_publicacao >= ANO_MINIMO:
                        info = {
                            "titulo": get_metadata_value(metadata, "dc.title"), # Usando o metadado oficial do título
                            "ano": ano_publicacao,
                            "data_completa": data_publicacao,
                            "orientador": get_metadata_value(metadata, "dc.contributor.advisor1"),
                            "palavras_chave": get_metadata_values(metadata, "dc.subject"),
                            "resumo": get_metadata_value(metadata, "dc.description.abstract"),
                            "link": f"https://repositorio.ufla.br/handle/{item.get('handle')}",
                            "uuid": uuid
                        }
                        
                        resultados_finais.append(info)
                    
                    uuids_processados.add(uuid)
            
            page_info = data.get("_embedded", {}).get("searchResult", {}).get("page", {})
            print(f"⏳ Processando página {page + 1} de {page_info.get('totalPages', 1)}...")
            
            if page >= page_info.get("totalPages", 1) - 1:
                break
                
            page += 1
            time.sleep(0.5) 
            
        except Exception as e:
            print(f"❌ Erro na página {page}: {e}")
            break

    print("\n" + "="*40)
    print("EXTRAÇÃO CONCLUÍDA")
    print("="*40)
    print(f"Total de trabalhos encontrados ({ANO_MINIMO} até agora): {len(resultados_finais)}")

    if resultados_finais:
        df = pd.DataFrame(resultados_finais)
        df = df.sort_values(by="ano", ascending=False)
        
        nome_arquivo = "todas_dissertacoes_ufla_recentes.csv"
        # O parâmetro quoting=1 (csv.QUOTE_ALL) garante que textos com ponto e vírgula não quebrem as colunas
        import csv
        df.to_csv(nome_arquivo, index=False, sep=",", encoding="utf-8-sig", quoting=csv.QUOTE_MINIMAL)
        print(f"✅ Dados salvos e ordenados com sucesso no arquivo: '{nome_arquivo}'")
    else:
        print("⚠️ Nenhum dado foi encontrado para ser salvo.")

if __name__ == "__main__":
    buscar_todas_dissertacoes_recentes()