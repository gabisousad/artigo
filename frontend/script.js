let currentQuestion = null;

// --- VARIÁVEIS DE CONTROLE METODOLÓGICO (9 RODADAS) ---
let totalQuestionsAsked = 0;
const MAX_QUESTIONS = 9; 
let correctAnswersCount = 0;

let idAluno = "";
let grupoAlgoritmico = ""; 
let aguardandoServidor = false; 
// -----------------------------------------------------

function resetInterface() {
    document.getElementById("feedback").innerHTML = "";
    document.getElementById("submitBtn").style.display = "inline-block"; // <-- CORRIGIDO AQUI!
    document.getElementById("nextBtn").style.display = "none";          
}

async function iniciarExperimento(event) {
    if (event) event.preventDefault();

    idAluno = "aluno_" + Date.now();
    grupoAlgoritmico = Math.random() < 0.5 ? "PADRAO" : "EMA";
    
    totalQuestionsAsked = 0;
    correctAnswersCount = 0;
    aguardandoServidor = false;
    
    document.getElementById("badgeGrupo").innerText = `Sessão: ${idAluno} | Configuração: ${grupoAlgoritmico}`;
    document.getElementById("tcleBlock").style.display = "none";
    document.getElementById("gameBlock").style.display = "block";
    
    try {
        await fetch("http://127.0.0.1:8000/reset-game", { method: "POST" });
    } catch (e) {
        console.error("Falha ao inicializar tabelas experimentais no backend.", e);
    }

    // Carrega a primeira pergunta passando o evento de controle de forma segura
    loadAIQuestion(event);
}

async function loadAIQuestion(event) {
    if (event) event.preventDefault();
    if (aguardandoServidor) return; 

    resetInterface();
    document.getElementById("question").innerText = "Aguarde, gerando a próxima questão...";
    document.getElementById("options").innerHTML = "";
    aguardandoServidor = true;

    try {
        const response = await fetch("http://127.0.0.1:8000/next-question");
        currentQuestion = await response.json();
        
        totalQuestionsAsked++; 
        renderQuestion();
    } catch (error) {
        document.getElementById("question").innerText = "Erro ao estabelecer conexão com o servidor local.";
    } finally {
        aguardandoServidor = false; 
    }
}

function nextQuestionFlow(event) {
    if (event) event.preventDefault();

    if (totalQuestionsAsked >= MAX_QUESTIONS) {
        showFinalScore();
        return;
    }

    loadAIQuestion(event);
}

function renderQuestion() {
    let faseTexto = "Fase 1: Ajuste Inicial";
    if (4 <= totalQuestionsAsked && totalQuestionsAsked <= 6) {
        faseTexto = "Fase 2: Teste de Sobrecarga";
    } else if (totalQuestionsAsked >= 7) {
        faseTexto = "Fase 3: Recuperabilidade";
    }

    document.getElementById("topic").innerText = `${faseTexto} | Progresso: ${totalQuestionsAsked} de ${MAX_QUESTIONS} | Área: ${currentQuestion.topic}`;
    document.getElementById("question").innerText = currentQuestion.question;

    let html = "";
    currentQuestion.options.forEach(option => {
        html += `
        <div style="margin: 12px 0;">
            <label style="cursor: pointer; font-size: 16px;">
                <input type="radio" name="answer" value="${option}" style="margin-right: 8px;">
                ${option}
            </label>
        </div>
        `;
    });
    document.getElementById("options").innerHTML = html;
}

async function submitAnswer(event) {
    if (event) event.preventDefault();

    const selected = document.querySelector('input[name="answer"]:checked');
    if (!selected) {
        alert("Por favor, selecione uma alternativa antes de confirmar.");
        return;
    }

    const isCorrect = selected.value === currentQuestion.answer;
    if (isCorrect) {
        correctAnswersCount++;
    }

    try {
        const response = await fetch("http://127.0.0.1:8000/submit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                id_aluno: idAluno,
                grupo: grupoAlgoritmico,
                current_round: totalQuestionsAsked,
                action: currentQuestion.topic, 
                user_answer: selected.value,
                correct_answer: currentQuestion.answer
            })
        });

        const result = await response.json();

        document.getElementById("feedback").innerHTML = `
            <div style="margin-top: 15px; padding: 12px; background-color: #f8f9fa; border-left: 4px solid #0056b3; font-size: 14px; color: #333;">
                Resposta processada e computada com sucesso no servidor local.<br>
                <span style="font-size: 12px; color: #666;">ID do arquivo de dados: ${idAluno}.csv</span>
            </div>
        `;

        document.getElementById("submitBtn").style.display = "none";
        const nextBtn = document.getElementById("nextBtn");
        
        if (totalQuestionsAsked >= MAX_QUESTIONS) {
            nextBtn.innerText = "Finalizar Teste e Ver Placar";
        } else {
            nextBtn.innerText = "Avançar";
        }
        nextBtn.style.display = "inline-block";

    } catch (error) {
        console.error("Erro na comunicação de submissão:", error);
        alert("Erro crítico ao gravar dados no servidor local.");
    }
}

function showFinalScore() {
    const percentage = ((correctAnswersCount / MAX_QUESTIONS) * 100).toFixed(0);
    
    document.querySelector(".container").innerHTML = `
        <div style="text-align: center; padding: 20px 0;">
            <h1>SESSÃO CONCLUÍDA</h1>
            <h2>Obrigado por contribuir com a pesquisa acadêmica!</h2>
            <hr style="margin: 20px 0; border: 0; border-top: 1px solid #ccc;">
            
            <p style="font-size: 18px;">
                Identificador do Relatório Salvo: <strong style="color: #0056b3;">${idAluno}.csv</strong>
            </p>
            <p style="font-size: 16px; margin-bottom: 10px;">
                Índice geral de acertos no questionário:
            </p>
            
            <div style="margin: 20px auto; width: 120px; height: 120px; line-height: 120px; border-radius: 50%; background: #e9ecef; font-size: 28px; font-weight: bold; color: #28a745; border: 4px solid #28a745;">
                ${percentage}%
            </div>
            
            <p style="font-size: 14px; color: #7f8c8d; font-style: italic; max-width: 500px; margin: 0 auto;">
                Suas interações geraram um mapeamento completo de comportamento do sistema frente a desvios de conceito não-estacionários (concept drift).
            </p>
            
            <hr style="margin: 20px 0; border: 0; border-top: 1px solid #ccc;">
            
            <button type="button" onclick="window.location.reload()" style="background: #0056b3; color: white; font-size: 16px; padding: 12px 30px; border: none; border-radius: 4px; width: 100%; cursor: pointer;">
                Disponibilizar Estação para o Próximo Participante
            </button>
        </div>
    `;
}