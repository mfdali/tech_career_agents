"""
Sistema de 2 Agentes ADK em Python
- Agente 1: Entrevistador de Carreira (coleta perfil do usuário)
- Agente 2: Planejador de Roadmap (gera o plano personalizado)
"""

import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# ===========================================================
# SKILL / PROMPT DO AGENTE 1 — ENTREVISTADOR
# ===========================================================
agent1_path = os.path.join(os.path.dirname(__file__), "AGENT 1 - Entrevistador de Carreira em Tecnologia.txt")
with open(agent1_path, 'r', encoding='utf-8') as f:
    AGENT1_SYSTEM_PROMPT = f.read()

# ===========================================================
# SKILL / PROMPT DO AGENTE 2 — PLANEJADOR DE ROADMAP
# ===========================================================
agent2_path = os.path.join(os.path.dirname(__file__), "AGENT 2 - Planejador de Carreiras.txt")
with open(agent2_path, 'r', encoding='utf-8') as f:
    AGENT2_SYSTEM_PROMPT = f.read()

# ===========================================================
# CLASSE AGENTE ADK
# ===========================================================
class ADKAgent:
    """Agente baseado em Google GenAI com histórico de conversa."""

    def __init__(self, name: str, system_prompt: str, model: str = "gemini-2.5-flash"):
        self.name = name
        self.system_prompt = system_prompt
        self.model = model
        self.history: list[types.Content] = []
        self.client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

    def send_message(self, user_message: str) -> str:
        """Envia uma mensagem e obtém a resposta do agente."""
        self.history.append(
            types.Content(role="user", parts=[types.Part(text=user_message)])
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=self.history,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                temperature=0.7,
                max_output_tokens=4096,
            ),
        )

        assistant_reply = response.text
        self.history.append(
            types.Content(role="model", parts=[types.Part(text=assistant_reply)])
        )
        return assistant_reply

    def reset(self):
        """Limpa o histórico de conversa."""
        self.history = []


# ===========================================================
# ORQUESTRADOR DO SISTEMA MULTI-AGENTE
# ===========================================================
class CareerAgentSystem:
    """
    Orquestra a conversa entre o usuário e os dois agentes:
    - Fase 1: Agente 1 (Entrevistador) coleta o perfil
    - Fase 2: Agente 2 (Planejador) gera o roadmap
    - Fase 3: Agente 2 continua respondendo dúvidas
    """

    HANDOFF_MARKER = "###DADOS_AGENTE###"
    HANDOFF_END = "###FIM_DADOS###"

    def __init__(self):
        self.agent1 = ADKAgent(
            name="Entrevistador de Carreira",
            system_prompt=AGENT1_SYSTEM_PROMPT,
        )
        self.agent2 = ADKAgent(
            name="Planejador de Roadmap",
            system_prompt=AGENT2_SYSTEM_PROMPT,
        )
        self.current_agent = self.agent1
        self.profile_data: dict | None = None
        self.handoff_done = False

    def _extract_profile(self, text: str) -> dict | None:
        """Extrai o JSON de perfil da mensagem do Agente 1."""
        if self.HANDOFF_MARKER not in text:
            return None
        try:
            start = text.index(self.HANDOFF_MARKER) + len(self.HANDOFF_MARKER)
            end = text.index(self.HANDOFF_END)
            json_str = text[start:end].strip()
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError) as e:
            print(f"[WARN] Falha ao extrair perfil: {e}")
            return None

    def _clean_response(self, text: str) -> str:
        """Remove o bloco JSON da resposta visível ao usuário."""
        if self.HANDOFF_MARKER in text:
            try:
                return text[:text.index(self.HANDOFF_MARKER)].strip()
            except ValueError:
                pass
        return text

    def chat(self, user_input: str) -> tuple[str, str]:
        """
        Processa a mensagem do usuário.
        Retorna: (nome_do_agente, resposta)
        """
        response = self.current_agent.send_message(user_input)

        # Verifica handoff do Agente 1 → Agente 2
        if not self.handoff_done and self.current_agent == self.agent1:
            profile = self._extract_profile(response)
            if profile:
                self.profile_data = profile
                self.handoff_done = True
                clean_response = self._clean_response(response)

                # Aciona o Agente 2 com os dados coletados
                handoff_message = (
                    f"Dados do Agente 1 recebidos. Gere o plano completo para:\n"
                    f"{json.dumps(profile, ensure_ascii=False, indent=2)}"
                )
                roadmap_response = self.agent2.send_message(handoff_message)
                self.current_agent = self.agent2

                # Retorna a transição + o roadmap
                return (
                    self.agent1.name,
                    clean_response + "\n\n" + "─" * 50 + "\n\n" + roadmap_response,
                )

        return self.current_agent.name, response

    def start(self) -> tuple[str, str]:
        """Inicia a conversa com a primeira mensagem do Agente 1."""
        opening = self.agent1.send_message("Olá! Pode começar a entrevista.")
        return self.agent1.name, opening


# ===========================================================
# INTERFACE CLI
# ===========================================================
def run_cli():
    """Executa o sistema no terminal."""
    print("\n" + "=" * 60)
    print("  🤖 SISTEMA DE AGENTES DE CARREIRA ADK")
    print("  Agente 1: Entrevistador | Agente 2: Planejador")
    print("=" * 60)
    print("  Digite 'sair' para encerrar | 'reset' para reiniciar")
    print("=" * 60 + "\n")

    system = CareerAgentSystem()
    agent_name, opening = system.start()
    print(f"[{agent_name}]: {opening}\n")

    while True:
        try:
            user_input = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando... Até logo!")
            break

        if not user_input:
            continue
        if user_input.lower() == "sair":
            print("Encerrando... Bons estudos! 🚀")
            break
        if user_input.lower() == "reset":
            system = CareerAgentSystem()
            agent_name, opening = system.start()
            print(f"\n[{agent_name}]: {opening}\n")
            continue

        agent_name, response = system.chat(user_input)
        print(f"\n[{agent_name}]:\n{response}\n")


if __name__ == "__main__":
    run_cli()