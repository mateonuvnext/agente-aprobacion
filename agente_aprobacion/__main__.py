"""CLI: python -m agente_aprobacion [--respuestas aprobar,rechazar ...]

Sin --respuestas te pregunta en la terminal. Con --respuestas corre sin intervención
(útil para ver el flujo completo de una vez).
"""

import argparse

from langgraph.types import Command

from .grafo import construir, estado_inicial


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="agente_aprobacion", description=__doc__.splitlines()[0])
    p.add_argument("--respuestas", default="", help="respuestas predefinidas, separadas por coma")
    args = p.parse_args(argv)
    respuestas = [r.strip() for r in args.respuestas.split(",") if r.strip()]

    grafo = construir()
    config = {"configurable": {"thread_id": "demo"}}
    entrada = estado_inicial()
    while True:
        resultado = grafo.invoke(entrada, config)
        pausas = resultado.get("__interrupt__")
        if not pausas:
            break
        propuesta = pausas[0].value["propuesta"]
        print(f"\n>> El agente propone: {propuesta['accion']} sobre {propuesta['sensor']}")
        print(f"   motivo: {propuesta['motivo']}")
        if respuestas:
            respuesta = respuestas.pop(0)
            print(f"   (respuesta predefinida: {respuesta})")
        else:
            respuesta = input("   ¿aprobar? [aprobar/rechazar]: ")
        entrada = Command(resume=respuesta)

    print("\nBITÁCORA")
    for linea in resultado["bitacora"]:
        print(" -", linea)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
