import json
import os
import requests
from dotenv import load_dotenv
from metrics import (
    load_data,
    receita_total,
    total_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento,
    receita_por_mes,
)

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Definição das ferramentas que a IA pode chamar
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obter_resumo_vendas",
            "description": "Retorna receita total, pedidos concluídos, ticket médio, clientes únicos e taxa de cancelamento. Pode filtrar por categoria.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Categoria específica (ex: Eletrônicos, Acessórios, Utilidades) ou 'Todas'.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_mensal",
            "description": "Retorna a receita total de pedidos concluídos mês a mês.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Categoria específica ou 'Todas'.",
                    }
                },
            },
        },
    },
]


def _executar_ferramenta(nome: str, argumentos: dict) -> str:
    df = load_data()
    categoria = argumentos.get("categoria")

    if nome == "obter_resumo_vendas":
        resultado = {
            "categoria": categoria or "Todas",
            "receita_total": receita_total(df, categoria),
            "pedidos_concluidos": total_pedidos(df, categoria),
            "ticket_medio": ticket_medio(df, categoria),
            "clientes_unicos": clientes_unicos(df, categoria),
            "taxa_cancelamento_percentual": taxa_cancelamento(df, categoria),
        }
        return json.dumps(resultado, ensure_ascii=False)

    if nome == "obter_receita_mensal":
        mensal = receita_por_mes(df, categoria)
        return mensal.to_json(orient="records", force_ascii=False)

    return json.dumps({"erro": f"Ferramenta desconhecida: {nome}"})


def perguntar_ao_agente(pergunta: str) -> str:
    if not OPENROUTER_API_KEY:
        return "Erro: OPENROUTER_API_KEY não encontrada no arquivo .env."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    messages = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um assistente de análise de vendas em português. "
                "SEMPRE use as ferramentas disponíveis para obter os números reais antes de responder. "
                "Nunca invente valores. Apresente valores monetários em reais (R$)."
            ),
        },
        {"role": "user", "content": pergunta},
    ]

    # 1ª chamada: a IA decide qual ferramenta usar
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": messages,
        "tools": TOOLS,
        "tool_choice": "auto",
    }

    resp = requests.post(API_URL, headers=headers, json=payload, timeout=60)
    if resp.status_code != 200:
        return f"Erro na API do OpenRouter ({resp.status_code}): {resp.text}"

    msg = resp.json()["choices"][0]["message"]
    tool_calls = msg.get("tool_calls")

    # Se a IA não pediu ferramenta, retorna a resposta direta
    if not tool_calls:
        return msg.get("content", "Sem resposta.")

    # Executa as ferramentas pedidas pela IA
    messages.append(msg)
    for tc in tool_calls:
        func_name = tc["function"]["name"]
        func_args = json.loads(tc["function"].get("arguments") or "{}")
        resultado_str = _executar_ferramenta(func_name, func_args)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": resultado_str,
            }
        )

    # 2ª chamada: a IA recebe os números exatos do Python e escreve a explicação
    payload_final = {
        "model": OPENROUTER_MODEL,
        "messages": messages,
    }
    resp_final = requests.post(API_URL, headers=headers, json=payload_final, timeout=60)
    if resp_final.status_code != 200:
        return f"Erro na resposta final ({resp_final.status_code}): {resp_final.text}"

    return resp_final.json()["choices"][0]["message"].get("content", "Sem resposta.")