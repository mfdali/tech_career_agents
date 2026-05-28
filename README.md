# 🤖 Sistema de 2 Agentes ADK — Carreira em Tecnologia

Sistema Multi-Agente construído com **ADK** em Python.

## Arquitetura

```
Usuário
  │
  ▼
Agente 1 (Entrevistador)
  │  Coleta perfil via conversa guiada
  │  Emite JSON de handoff quando completo
  ▼
Agente 2 (Planejador de Roadmap)
  │  Recebe JSON do Agente 1
  │  Gera plano completo de 90 dias
  │  Continua respondendo dúvidas
  ▼
Usuário
```

## Instalação

```bash
pip install -r requirements.txt
cp .env.example .env
# Edite o .env com sua GEMINI_API_KEY
```

Obtenha sua chave em: https://aistudio.google.com/app/apikey

## Agente

Crie o agente
```bash
adk create career_advisor
```
## Execução

### Interface Web (Streamlit)
```bash
streamlit run app.py
```

### Terminal (CLI)
```bash
python agents_adk.py
```

## Estrutura dos Arquivos

| Arquivo          | Descrição                                         |
|------------------|---------------------------------------------------|
| `agent.py`       | Lógica central: ADKAgent, CareerAgentSystem, CLI  |
| `app.py`         | Interface web Streamlit                           |
| `AGENT 1.txt`    | Instruções do agente entrevistador                |
| `AGENT 2.txt`    | Instruções do agente planejador de carreira       |
| `requirements.txt` | Dependências Python                             |
| `.env.example`   | Template de variáveis de ambiente                 |

## Como Funciona

1. **Agente 1 (Entrevistador)** inicia a conversa, faz 6 perguntas uma a uma sobre carreira, horas, experiência, objetivo, preferências e interesses.

2. **Handoff automático**: Quando o Agente 1 coleta todos os dados, ele emite um bloco `###DADOS_AGENTE### ... ###FIM_DADOS###` que o orquestrador detecta automaticamente.

3. **Agente 2 (Planejador)** recebe o JSON de perfil e gera um roadmap completo de 90 dias: visão do dia a dia, mapa de skills, roadmap, projeto de portfólio, roteiro de entrevistas e trilha DIO.

4. **Fase de dúvidas**: Após o roadmap, o Agente 2 continua na conversa respondendo qualquer pergunta do usuário sobre o plano.
