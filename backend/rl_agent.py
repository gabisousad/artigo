import random

class RLAgent:
    def __init__(self):
        # Temas alinhados com o escopo do projeto
        self.q_table = {
            "Matemática": 0.5,
            "História": 0.5,
            "Física": 0.5,
            "Biologia": 0.5,
            "Geografia": 0.5,
            "Literatura": 0.5,
            "portugues": 0.5
        }
        self.alpha = 0.2
        self.epsilon = 0.2

    def choose_action(self):
        # Estratégia Epsilon-Greedy
        if random.random() < self.epsilon:
            return random.choice(list(self.q_table.keys()))
        return max(self.q_table, key=self.q_table.get)

    def update(self, action, reward, usar_esquecimento=True):
        if action not in self.q_table:
            return 0.5
            
        old_q = self.q_table[action]
        
        if usar_esquecimento:
            # Fórmula da Média Móvel Exponencial (EMA) do seu artigo
            new_q = old_q + self.alpha * (reward - old_q)
        else:
            # Algoritmo tradicional acumula o histórico com atualização amortecida
            new_q = old_q + (self.alpha / 2) * (reward - old_q)
            
        self.q_table[action] = new_q
        return new_q