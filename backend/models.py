from pydantic import BaseModel

class QuestionRequest(BaseModel):
    topic: str  # Modelo estrito para o Modo Livre

class AnswerRequest(BaseModel):
    id_aluno: str
    grupo: str
    current_round: int
    action: str  # Nome unificado para o tema da pergunta
    user_answer: str
    correct_answer: str