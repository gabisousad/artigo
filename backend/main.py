import csv
import os
import json
import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from models import AnswerRequest, QuestionRequest
from rl_agent import RLAgent
from gemini_service import generate_question

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

LOG_DIR = "logs_experimento"
os.makedirs(LOG_DIR, exist_ok=True)

# Instancia o agente global
agent = RLAgent()

# =================================================================
# BANCO DE DADOS DE CONTINGÊNCIA (USADO SE A API FORA DO AR OU SEM COTA)
# =================================================================
# BANCO DE DADOS DE CONTINGÊNCIA AMPLIADO PARA O EXPERIMENTO NA UFC
BANCO_QUESTOES = {
    "Matemática": [
        {"question": "Qual é o valor da derivada da função f(x) = 3x² + 5x no ponto x = 1?", "options": ["11", "6", "5", "8"], "answer": "11"},
        {"question": "Invertendo-se a matriz quadrada A de ordem 2, seu determinante original era 5. Qual o determinante da matriz inversa?", "options": ["1/5", "-5", "5", "2/5"], "answer": "1/5"},
        {"question": "Em uma progressão aritmética onde o primeiro termo é 4 e a razão é 3, qual é o décimo termo?", "options": ["31", "34", "28", "40"], "answer": "31"},
        {"question": "Seja uma matriz quadrada A de ordem 2 com determinante igual a 5. Qual o valor do determinante de 2A?", "options": ["20", "10", "5", "25"], "answer": "20"},
        {"question": "Qual é o valor do limite de (x² - 9)/(x - 3) quando x tende a 3?", "options": ["6", "3", "0", "Não existe"], "answer": "6"},
        {"question": "Uma urna contém 5 bolas brancas e 3 bolas pretas. Duas bolas são retiradas ao acaso, sem reposição. Qual a probabilidade de ambas serem brancas?", "options": ["5/14", "25/64", "5/28", "15/56"], "answer": "5/14"}
    ],
    "portugues": [
        {"question": "Assinale a alternativa em que a regência verbal está em conformidade com a norma-padrão:", "options": ["Assisti ao filme ontem.", "Assisti o filme ontem.", "Esqueci do livro em casa.", "Simpatizei com o diretor."], "answer": "Assisti ao filme ontem."},
        {"question": "Indique a frase onde o uso da crase está INCORRETO:", "options": ["Refiro-me à piadas de mau gosto.", "Entreguei o relatório à diretora.", "Chegamos à universidade antes do meio-dia.", "O motorista virou à esquerda na avenida."], "answer": "Refiro-me à piadas de mau gosto."},
        {"question": "Qual das palavras abaixo está grafada CORRETAMENTE segundo o acordo ortográfico?", "options": ["Autoestima", "Idéia", "Vôo", "Micro-ondas"], "answer": "Autoestima"},
        {"question": "Assinale a opção em que a palavra 'que' funciona como pronome relativo:", "options": ["O livro que li é excelente.", "Quero que você estude mais.", "Que belo dia para caminhar!", "Disseram que o ônibus quebrou."], "answer": "O livro que li é excelente."},
        {"question": "Em qual das alternativas ocorre uma ambiguidade?", "options": ["O aluno viu o professor em seu carro.", "O jovem comprou uma casa nova no centro.", "A professora explicou a matéria com calma.", "Os estudantes terminaram a prova cedo."], "answer": "O aluno viu o professor em seu carro."}
    ],
    "História": [
        {"question": "O que caracterizou o período da Pax Romana no Império Romano?", "options": ["Estabilidade política e expansão comercial.", "Fim imediato da escravidão.", "Invasões bárbaras massivas.", "Adoção instantânea do Cristianismo."], "answer": "Estabilidade política e expansão comercial."},
        {"question": "Qual foi o principal estopim para o início da Primeira Guerra Mundial em 1914?", "options": ["O assassinato do arquiduque Francisco Ferdinando.", "A invasão da Polônia pela Alemanha.", "A queda da Bolsa de Valores de Nova York.", "A assinatura do Tratado de Versalhes."], "answer": "O assassinato do arquiduque Francisco Ferdinando."},
        {"question": "A queda do Muro de Berlim, em 1989, simbolizou o fim iminente de qual período histórico?", "options": ["Guerra Fria", "Segunda Guerra Mundial", "Absolutismo", "Imperialismo Europeu"], "answer": "Guerra Fria"},
        {"question": "Quem foi o principal líder da Revolução Russa de 1917, responsável pela implementação do regime socialista?", "options": ["Vladimir Lenin", "Josef Stalin", "Leon Trotsky", "Nikita Khrushchev"], "answer": "Vladimir Lenin"},
        {"question": "O Código de Hamurabi, famoso pelo princípio do 'Olho por olho, dente por dente', pertencia a qual civilização da antiguidade?", "options": ["Babilônica", "Egípcia", "Grega", "Fenícia"], "answer": "Babilônica"}
    ],
    "Física": [
        {"question": "Um corpo de massa 2kg é submetido a uma força constante de 10N. Qual a aceleração adquirida?", "options": ["5 m/s²", "20 m/s²", "0.2 m/s²", "12 m/s²"], "answer": "5 m/s²"},
        {"question": "De acordo com a Primeira Lei da Termodinâmica, se um sistema recebe 500 J de calor e realiza um trabalho de 200 J, qual a variação da sua energia interna?", "options": ["300 J", "700 J", "200 J", "-300 J"], "answer": "300 J"},
        {"question": "Qual fenômeno ondulatório explica o desvio na frequência percebida de uma onda sonora quando a fonte se move em relação ao observador?", "options": ["Efeito Doppler", "Refração", "Difração", "Ressonância"], "answer": "Efeito Doppler"},
        {"question": "Um circuito elétrico possui um resistor de 10 ohms alimentado por uma fonte de 220V. Qual a corrente que flui por ele?", "options": ["22 A", "2200 A", "0.045 A", "11 A"], "answer": "22 A"},
        {"question": "Qual partícula subatômica possui carga elétrica negativa e órbita ao redor do núcleo do átomo?", "options": ["Elétron", "Próton", "Nêutron", "Fóton"], "answer": "Elétron"}
    ],
    "Biologia": [
        {"question": "Qual organela celular é responsável pela respiração celular e produção de ATP?", "options": ["Mitocôndria", "Complexo de Golgi", "Ribossomo", "Lisossomo"], "answer": "Mitocôndria"},
        {"question": "No processo de duplicação do DNA, qual enzima é responsável por adicionar os novos nucleotídeos à fita molde?", "options": ["DNA Polimerase", "RNA Primase", "Helicase", "Ligase"], "answer": "DNA Polimerase"},
        {"question": "Qual tipo de relação ecológica ocorre quando indivíduos de espécies diferentes se associam e ambos se beneficiam de forma obrigatória?", "options": ["Mutualismo", "Protocooperação", "Comensalismo", "Parasitismo"], "answer": "Mutualismo"},
        {"question": "Qual hormônio vegetal é o principal responsável pelo amadurecimento de frutos?", "options": ["Etileno", "Auxina", "Giberelina", "Citocinina"], "answer": "Etileno"},
        {"question": "Em qual das seguintes estruturas humanas ocorre a maior parte da absorção dos nutrientes da digestão?", "options": ["Intestino delgado", "Estômago", "Intestino grosso", "Esôfago"], "answer": "Intestino delgado"}
    ],
    "Geografia": [
        {"question": "Qual o principal fator responsável pela ocorrência das estações do ano?", "options": ["A inclinação do eixo terrestre e o movimento de translação.", "O movimento de rotação da Terra.", "A distância variável entre a Terra e a Lua.", "As correntes marítimas globais."], "answer": "A inclinação do eixo terrestre e o movimento de translação."},
        {"question": "Qual é a camada mais interna e de maior temperatura da estrutura geológica da Terra?", "options": ["Núcleo", "Manto", "Crosta terrestre", "Litosfera"], "answer": "Núcleo"},
        {"question": "O fenômeno climático caracterizado pelo aquecimento anormal das águas superficiais do Oceano Pacífico Equatorial chama-se:", "options": ["El Niño", "La Niña", "Efeito Estufa", "Inversão Térmica"], "answer": "El Niño"},
        {"question": "Qual é a capital atual da Austrália?", "options": ["Canberra", "Sydney", "Melbourne", "Brisbane"], "answer": "Canberra"},
        {"question": "Que nome se dá ao processo de migração diária de trabalhadores entre cidades vizinhas e grandes centros urbanos?", "options": ["Migração pendular", "Êxodo rural", "Transumância", "Migração sazonal"], "answer": "Migração pendular"}
    ],
    "Literatura": [
        {"question": "Quem é o autor do romance clássico 'Dom Casmurro'?", "options": ["Machado de Assis", "José de Alencar", "Clarice Lispector", "Aluísio Azevedo"], "answer": "Machado de Assis"},
        {"question": "A obra 'O Cortiço', de Aluísio Azevedo, é o maior expoente de qual movimento literário no Brasil?", "options": ["Naturalismo", "Romantismo", "Realismo", "Modernismo"], "answer": "Naturalismo"},
        {"question": "Qual fase do Modernismo brasileiro ficou conhecida pela geração de 1922 e a Semana de Arte Moderna?", "options": ["Primeira Fase (Heroica)", "Segunda Fase (Consolidação)", "Terceira Fase (Geração de 45)", "Pré-Modernismo"], "answer": "Primeira Fase (Heroica)"},
        {"question": "Quem escreveu o poema épico português 'Os Lusíadas'?", "options": ["Luís de Camões", "Fernando Pessoa", "Eça de Queirós", "Gil Vicente"], "answer": "Luís de Camões"},
        {"question": "O romance 'Vidas Secas', que retrata a fuga de uma família da seca do Nordeste, foi escrito por:", "options": ["Graciliano Ramos", "Jorge Amado", "Rachel de Queiroz", "José Lins do Rego"], "answer": "Graciliano Ramos"}
    ]
}

@app.post("/reset-game")
def reset_game():
    global agent
    agent = RLAgent()
    return {"status": "Ambiente reinicializado para o próximo participante."}

@app.get("/next-question")
def next_question():
    topic = agent.choose_action()
    
    try:
        # TENTA USAR A API DO GEMINI PRIMEIRO (Plano A)
        print(f"Buscando pergunta via API Gemini para o tema: {topic}...")
        question = generate_question(topic)
    except Exception as e:
        # SE A COTA ACABAR (ERRO 429) OU CAIR (ERRO 503), USA O BANCO LOCAL (Plano B)
        print(f"Aviso: API do Gemini indisponível ou cota esgotada. Usando banco local para {topic}. Erro: {e}")
        tema_busca = topic if topic in BANCO_QUESTOES else "Matemática"
        question = random.choice(BANCO_QUESTOES[tema_busca])
        
    return {
        "topic": topic,
        **question
    }

@app.post("/question-by-topic")
def question_by_topic(request: QuestionRequest):
    try:
        # TENTA USAR A API NO MODO LIVRE
        print(f"Buscando pergunta via API Gemini (Modo Livre) para: {request.topic}...")
        question = generate_question(request.topic)
    except Exception as e:
        # FALLBACK PARA O MODO LIVRE
        print(f"Aviso: API instável no Modo Livre. Usando banco local para {request.topic}. Erro: {e}")
        tema_busca = request.topic if request.topic in BANCO_QUESTOES else "Matemática"
        question = random.choice(BANCO_QUESTOES[tema_busca])
        
    return {
        "topic": request.topic,
        **question
    }

@app.post("/submit")
def submit_answer(data: AnswerRequest):
    if 4 <= data.current_round <= 6:
        fase = "Choque"
        reward = 0
    else:
        fase = "Normal/Recuperacao"
        reward = 1 if data.user_answer == data.correct_answer else 0

    usar_esq = True if data.grupo == "EMA" else False
    new_q = agent.update(data.action, reward, usar_esquecimento=usar_esq)

    file_path = os.path.join(LOG_DIR, f"{data.id_aluno}.csv")
    file_exists = os.path.isfile(file_path)

    with open(file_path, mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow([
                "id_aluno", "rodada", "grupo", "tema_escolhido", 
                "resposta_aluno", "fase", "reward", "q_table_estado"
            ])
        
        writer.writerow([
            data.id_aluno,
            data.current_round,
            data.grupo,
            data.action,
            "Acertou" if data.user_answer == data.correct_answer else "Errou",
            fase,
            reward,
            json.dumps(agent.q_table, ensure_ascii=False)
        ])

    return {
        "reward": reward,
        "new_q": new_q,
        "q_table": agent.q_table
    }