import pandas as pd
import google.generativeai as genai
import os

# --- 1. Configuração da API do Gemini ---
# Substitua 'SUA_CHAVE_AQUI' pela chave gerada no Google AI Studio
CHAVE_API = "SUA_CHAVE_AQUI" 
genai.configure(api_key=CHAVE_API)

# Usaremos o modelo Flash, que é rápido e excelente para grandes blocos de texto
modelo = genai.GenerativeModel('gemini-1.5-flash')

def carregar_dados(caminho_arquivo):
    """Lê o CSV gerado no passo anterior."""
    try:
        # Usamos o mesmo separador e encoding do script de extração
        df = pd.read_csv(caminho_arquivo, sep=";", encoding="utf-8-sig")
        # Removemos linhas onde o resumo está vazio
        df = df.dropna(subset=['resumo'])
        return df
    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho_arquivo}' não foi encontrado.")
        return None

def preparar_contexto(df, limite_trabalhos=15):
    """
    Monta uma string gigante com os resumos para enviar à IA.
    Limitamos a quantidade para focar na qualidade e não estourar o limite de tokens.
    """
    # Pegamos os trabalhos mais recentes ou uma amostra relevante
    amostra = df.head(limite_trabalhos)
    
    contexto = ""
    for index, row in amostra.iterrows():
        contexto += f"\n--- TRABALHO {index + 1} ---\n"
        contexto += f"TÍTULO: {row['titulo']}\n"
        contexto += f"PALAVRAS-CHAVE: {row['palavras_chave']}\n"
        contexto += f"RESUMO: {row['resumo']}\n"
    
    return contexto

def analisar_lacunas(contexto_textual):
    """Envia o contexto para o Gemini com um prompt focado em inovação e impacto local."""
    
    print("🧠 Enviando dados para o Gemini processar... (isso pode levar alguns segundos)\n")
    
    prompt = f"""
    Você é um pesquisador sênior em Ciência da Computação, especialista em Engenharia de Software e Tecnologias Assistivas.
    
    Abaixo, forneço resumos de dissertações de mestrado já defendidas. Analise-os cuidadosamente:
    {contexto_textual}
    
    Com base EXCLUSIVAMENTE nos textos acima, elabore um relatório estruturado contendo:
    
    1. DIAGNÓSTICO DO ESTADO DA ARTE: Quais tecnologias, metodologias ou abordagens dominam esses trabalhos?
    2. LACUNAS E LIMITAÇÕES: O que os autores consistentemente deixam como "trabalhos futuros"? Quais as limitações práticas dessas pesquisas?
    3. OPORTUNIDADES DE INOVAÇÃO (O FOCO PRINCIPAL): Sugira 3 ideias concretas e inéditas de dissertação que cruzem as lacunas encontradas com o seguinte cenário prático:
       - Desenvolvimento de uma ferramenta digital ou uso de Realidade Virtual/Aumentada (VR/AR).
       - Aplicação como projeto de extensão universitária.
       - Foco direto no apoio à comunidade autista em uma instituição local (como a AMA) na cidade de São Sebastião do Paraíso, MG.
       - A solução deve resolver um problema real de usabilidade, acessibilidade ou aprendizado que os trabalhos anteriores não resolveram.
       
    Formate a saída em Markdown, de forma clara, objetiva e acadêmica.
    """
    
    try:
        resposta = modelo.generate_content(prompt)
        return resposta.text
    except Exception as e:
        return f"Erro na comunicação com a API: {e}"

# --- 2. Execução Principal ---
if __name__ == "__main__":
    arquivo_csv = "dissertacoes_ufla_filtradas.csv"
    
    print("📊 Carregando a base de conhecimento local...")
    df_dissertacoes = carregar_dados(arquivo_csv)
    
    if df_dissertacoes is not None and not df_dissertacoes.empty:
        print(f"✅ {len(df_dissertacoes)} trabalhos carregados com sucesso.")
        
        # Prepara os textos
        textos_para_ia = preparar_contexto(df_dissertacoes, limite_trabalhos=20)
        
        # Chama a IA
        relatorio_inovacao = analisar_lacunas(textos_para_ia)
        
        # Exibe no terminal
        print("\n" + "="*60)
        print("💡 RELATÓRIO DE OPORTUNIDADES GERADO PELA IA")
        print("="*60 + "\n")
        print(relatorio_inovacao)
        
        # Salva o resultado em um arquivo Markdown para leitura posterior
        nome_relatorio = "oportunidades_pesquisa_mestrado.md"
        with open(nome_relatorio, "w", encoding="utf-8") as f:
            f.write(relatorio_inovacao)
        print(f"\n📁 Relatório completo salvo em '{nome_relatorio}'.")
    else:
        print("⚠️ Não foi possível realizar a análise devido a problemas com o arquivo de dados.")  