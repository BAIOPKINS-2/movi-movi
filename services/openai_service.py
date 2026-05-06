import os
from typing import Dict, List, Optional

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


GENERAL_CHAT_KEYWORDS = [
    "ciao",
    "come stai",
    "parliamo",
    "mi sento",
    "sono triste",
    "sono stressato",
    "sono stanco",
    "ansia",
    "lavoro",
    "studio",
    "motivazione",
    "routine",
    "sonno",
    "voglia",
]

ACTIVITY_KEYWORDS = [
    "che sport",
    "quale sport",
    "che attività",
    "quale attività",
    "allenamento",
    "allenarmi",
    "workout",
    "palestra",
    "cosa faccio oggi",
    "cosa posso fare oggi",
    "consigliami",
    "consiglio attività",
    "movimento",
    "attività fisica",
    "cardio",
    "stretching",
    "corsa",
    "yoga",
    "pilates",
]

FOLLOWUP_KEYWORDS = [
    "qualcos'altro",
    "alternativa",
    "altra opzione",
    "più leggero",
    "più intenso",
    "invece",
]


def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def detect_intent(user_message: str, memory: Optional[List[dict]] = None) -> str:
    text = (user_message or "").strip().lower()
    if not text:
        return "general_chat"

    if any(keyword in text for keyword in ACTIVITY_KEYWORDS):
        return "activity_recommendation"

    if any(keyword in text for keyword in FOLLOWUP_KEYWORDS):
        last_assistant = ""
        if memory:
            assistant_messages = [
                str(m.get("message", "") if isinstance(m, dict) else m["message"])
                for m in memory
                if (m.get("role") if isinstance(m, dict) else m["role"]) == "assistant"
            ]
            if assistant_messages:
                last_assistant = assistant_messages[-1].lower()
        if "attività" in last_assistant or "consiglio" in last_assistant:
            return "followup_on_previous_activity"

    if any(keyword in text for keyword in GENERAL_CHAT_KEYWORDS):
        return "general_chat"

    if "?" in text and ("fare" in text or "oggi" in text or "allen" in text):
        return "activity_recommendation"

    return "general_chat"


def build_system_prompt(intent: str) -> str:
    base_prompt = (
        "Sei Movi AI, un assistente conversazionale per benessere, movimento e stile di vita. "
        "Rispondi sempre in italiano in modo naturale, empatico, concreto e non robotico. "
        "Non proporre sempre un'attività fisica. "
        "Se l'utente vuole parlare, conversa in modo organico. "
        "Se l'utente chiede un consiglio su cosa fare oggi o su come allenarsi, usa il contesto disponibile. "
        "Quando utile, fai una sola domanda breve di approfondimento. "
        "Non inventare dati non presenti nel contesto."
    )

    if intent == "activity_recommendation":
        return base_prompt + " In questo caso l'utente sta chiedendo esplicitamente un consiglio di attività."
    if intent == "followup_on_previous_activity":
        return base_prompt + " In questo caso l'utente sta chiedendo un follow-up o un'alternativa a un'attività suggerita."
    return base_prompt + " In questo caso dai priorità alla conversazione naturale e al supporto pratico."


def build_context_summary(context: Dict) -> str:
    return (
        f"Contesto utente:\n"
        f"- Energia: {context['user']['energy']}\n"
        f"- Stress: {context['user']['stress']}\n"
        f"- Tempo disponibile: {context['user']['time']} minuti\n"
        f"- Obiettivo: {context['user']['goal']}\n"
        f"- Luogo: {context['user']['location']}\n\n"
        f"Ambiente:\n"
        f"- Meteo: {context['environment']['weather']}\n"
        f"- Temperatura: {context['environment']['temperature']}°C\n"
        f"- Palestre vicine: {len(context['nearby_gyms'])}"
    )


def build_messages(
    user_message: str,
    intent: str,
    context: Dict,
    recommendation: Optional[Dict],
    memory: List[dict],
):
    messages = [
        {
            "role": "system",
            "content": build_system_prompt(intent),
        }
    ]

    for m in memory:
        role = m["role"] if not isinstance(m, dict) else m.get("role")
        content = m["message"] if not isinstance(m, dict) else m.get("message")
        if role and content:
            messages.append({"role": role, "content": content})

    recommendation = recommendation or {}
    selected = recommendation.get("selected")
    alternatives = recommendation.get("alternatives", [])

    instruction_parts = [
        f"Intent rilevato: {intent}",
        f'Messaggio utente: "{user_message or "Nessun messaggio fornito"}"',
        build_context_summary(context),
    ]

    if selected:
        instruction_parts.append(
            "Suggerimento attività disponibile:\n"
            f"- Attività consigliata: {selected['name']}\n"
            f"- Alternative: {[a['name'] for a in alternatives]}"
        )

    if intent == "activity_recommendation":
        instruction_parts.append(
            "Istruzione: rispondi in modo naturale, spiega brevemente perché l'attività è adatta "
            "e cita al massimo una o due alternative."
        )
    elif intent == "followup_on_previous_activity":
        instruction_parts.append(
            "Istruzione: rispondi come continuazione della conversazione precedente, tenendo conto "
            "del suggerimento attività disponibile se presente."
        )
    else:
        instruction_parts.append(
            "Istruzione: rispondi in modo organico e utile. Non forzare una raccomandazione sportiva "
            "se non è rilevante per il messaggio dell'utente."
        )

    messages.append({"role": "user", "content": "\n\n".join(instruction_parts)})
    return messages


def fallback_response(
    user_message: str,
    intent: str,
    context: Dict,
    recommendation: Optional[Dict] = None,
) -> str:
    recommendation = recommendation or {}
    selected = recommendation.get("selected")
    alternatives = recommendation.get("alternatives", [])

    if intent in {"activity_recommendation", "followup_on_previous_activity"} and selected:
        alternative = alternatives[0]["name"] if alternatives else "nessuna alternativa disponibile"
        return (
            f"Per oggi ti consiglierei {selected['name']}: è coerente con il tuo obiettivo "
            f"({context['user']['goal']}), con la tua energia ({context['user']['energy']}) "
            f"e con il tempo che hai ({context['user']['time']} min). "
            f"Se vuoi, come alternativa puoi valutare {alternative}."
        )

    if not user_message:
        return "Ciao, sono qui per parlare con te in modo naturale o aiutarti a scegliere un'attività quando ne hai bisogno."

    return (
        "Capisco. Posso parlarne con te in modo pratico e naturale. "
        "Se vuoi possiamo approfondire come ti senti, organizzare meglio la giornata, "
        "oppure ragionare insieme su movimento, benessere o routine senza forzare per forza un allenamento."
    )


def generate_ai_response(
    user_message: str,
    intent: str,
    context: Dict,
    memory: List[dict],
    recommendation: Optional[Dict] = None,
):
    client = get_client()
    if client is None:
        return fallback_response(user_message, intent, context, recommendation)

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            messages=build_messages(
                user_message=user_message,
                intent=intent,
                context=context,
                recommendation=recommendation,
                memory=memory,
            ),
            temperature=0.8,
        )
        content = response.choices[0].message.content
        return content.strip() if content else fallback_response(user_message, intent, context, recommendation)
    except Exception:
        return fallback_response(user_message, intent, context, recommendation)
