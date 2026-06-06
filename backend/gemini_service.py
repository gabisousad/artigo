from google import genai
from google.genai import types  # Import necessário para ativar as ferramentas
import json
import os

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def generate_question(topic):
    # O prompt agora pede explicitamente para a IA usar a busca da web para trazer dados atuais
    prompt = f"""
    Use a busca do Google para encontrar um fato real, marcante ou uma notícia recente sobre o tema: '{topic}'.
    Com base nessa informação atualizada da internet, gere uma pergunta de múltipla escolha em português.

    Você deve retornar APENAS o objeto JSON, sem formatação markdown (sem ```json).
    
    Estrutura estrita do JSON:
    {{
      "question": "Texto da pergunta contextualizada com a busca recente",
      "options": ["Opção A", "Opção B", "Opção C", "Opção D"],
      "answer": "A resposta correta idêntica a uma das opções"
    }}
    """

    # Ativando o Grounding com Google Search através do config/tools
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}]  # <-- ESSA LINHA ATIVA O GROUNDING!
        )
    )

    text = response.text.strip()
    
    # Limpeza de segurança caso a IA insista no markdown
    text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except Exception as e:
        print(f"Erro ao decodificar JSON: {e}. Texto recebido: {text}")
        # Pergunta padrão de segurança caso a IA falhe na formatação do JSON
        return {
            "question": f"Qual o conceito fundamental de {topic}?",
            "options": ["Opção Correta", "Errada 1", "Errada 2", "Errada 3"],
            "answer": "Opção Correta"
        }