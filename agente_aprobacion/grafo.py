"""Agente con compuerta humana en LangGraph.

Flujo: observar -> proponer -> (pausa) -> aprobar/rechazar -> ejecutar o descartar -> registrar.

Reglas del ejemplo:
- El agente solo PROPONE. Nunca ejecuta sin una decisión humana.
- La pausa usa interrupt(); el grafo se reanuda con la respuesta de la persona.
- Todo queda en la bitácora del estado.
- Los eventos son ficticios (lecturas de sensores de un almacén de ejemplo).
"""

from typing import Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

EVENTOS_DEMO = [
    {"sensor": "temp-almacen", "lectura": 26.0, "limite": 28.0, "unidad": "°C"},
    {"sensor": "temp-almacen", "lectura": 31.4, "limite": 28.0, "unidad": "°C"},
    {"sensor": "humedad-almacen", "lectura": 64.0, "limite": 70.0, "unidad": "%"},
    {"sensor": "temp-cuarto-frio", "lectura": 9.8, "limite": 6.0, "unidad": "°C"},
]


class Estado(TypedDict, total=False):
    eventos: list[dict]
    indice: int
    evento_actual: dict | None
    propuesta: dict | None
    decision: str | None
    bitacora: list[str]


def _log(estado: Estado, texto: str) -> list[str]:
    return [*estado.get("bitacora", []), texto]


def observar(estado: Estado) -> dict[str, Any]:
    i = estado.get("indice", 0)
    eventos = estado.get("eventos", [])
    if i >= len(eventos):
        return {"evento_actual": None, "bitacora": _log(estado, "sin más eventos")}
    evento = eventos[i]
    return {"evento_actual": evento, "indice": i + 1,
            "bitacora": _log(estado, f"observado: {evento['sensor']} = {evento['lectura']} {evento['unidad']}")}


def proponer(estado: Estado) -> dict[str, Any]:
    e = estado["evento_actual"]
    # regla simple: si la lectura supera el límite, proponer revisar el sensor
    if e["lectura"] > e["limite"]:
        propuesta = {
            "accion": "revisar_sensor",
            "sensor": e["sensor"],
            "motivo": f"{e['lectura']} {e['unidad']} sobre el límite {e['limite']} {e['unidad']}",
        }
    else:
        propuesta = None
    return {"propuesta": propuesta,
            "bitacora": _log(estado, "sin propuesta: dentro de límite" if propuesta is None
                             else f"propuesta: {propuesta['accion']} sobre {propuesta['sensor']}")}


def decidir_humano(estado: Estado) -> dict[str, Any]:
    # aquí se detiene el grafo hasta que una persona responda
    respuesta = interrupt({"pregunta": "¿aprobar la propuesta?", "propuesta": estado["propuesta"]})
    decision = "aprobar" if str(respuesta).strip().lower().startswith("a") else "rechazar"
    return {"decision": decision, "bitacora": _log(estado, f"decisión humana: {decision}")}


def ejecutar(estado: Estado) -> dict[str, Any]:
    # simulado: no toca ningún sistema real
    p = estado["propuesta"]
    return {"bitacora": _log(estado, f"ejecutado (simulado): {p['accion']} sobre {p['sensor']}")}


def descartar(estado: Estado) -> dict[str, Any]:
    return {"bitacora": _log(estado, "propuesta descartada por la persona")}


def decidir_ruta(estado: Estado) -> str:
    if estado.get("propuesta") is None:
        return "siguiente"
    return "compuerta"


def tras_decision(estado: Estado) -> str:
    return "ejecutar" if estado.get("decision") == "aprobar" else "descartar"


def tras_observar(estado: Estado) -> str:
    return "fin" if estado.get("evento_actual") is None else "proponer"


def construir(eventos: list[dict] | None = None):
    g = StateGraph(Estado)
    g.add_node("observar", observar)
    g.add_node("proponer", proponer)
    g.add_node("compuerta", decidir_humano)
    g.add_node("ejecutar", ejecutar)
    g.add_node("descartar", descartar)

    g.add_edge(START, "observar")
    g.add_conditional_edges("observar", tras_observar, {"proponer": "proponer", "fin": END})
    g.add_conditional_edges("proponer", decidir_ruta, {"compuerta": "compuerta", "siguiente": "observar"})
    g.add_conditional_edges("compuerta", tras_decision, {"ejecutar": "ejecutar", "descartar": "descartar"})
    g.add_edge("ejecutar", "observar")
    g.add_edge("descartar", "observar")
    return g.compile(checkpointer=MemorySaver())


def estado_inicial(eventos: list[dict] | None = None) -> Estado:
    return {"eventos": eventos if eventos is not None else EVENTOS_DEMO, "indice": 0, "bitacora": []}
