<div align="center">

# agente-aprobacion

**Un agente que propone y se detiene. Nada se ejecuta hasta que una persona lo aprueba.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2%2B-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![uv](https://img.shields.io/badge/gestor-uv-DE5FE9)](https://docs.astral.sh/uv/)
[![Tests](https://img.shields.io/badge/tests-4%20passing-success)](#-correr-las-pruebas)
[![Licencia](https://img.shields.io/badge/licencia-MIT-blue)](LICENSE)
[![Hecho en Mac](https://img.shields.io/badge/probado%20en-MacBook%20Air%20M3%2016%20GB-111)](#-requisitos)

[Qué aprenderás](#-qué-aprenderás) · [Cómo funciona](#-cómo-funciona) · [Probarlo](#-probarlo-en-5-minutos) · [Conceptos](#-conceptos-clave) · [Límites](#-qué-es-y-qué-no-es)

</div>

---

## Qué es

Muchos agentes de IA hacen algo en cuanto tienen una idea. Este repo muestra el patrón contrario: **el agente propone, la persona decide, y solo después se actúa**.

El ejemplo es una bodega con sensores. El agente lee lecturas (temperatura, humedad), compara cada una con su límite y, si algo se sale, **propone** revisar el sensor. Ahí se pausa. Una persona escribe `aprobar` o `rechazar`, y el grafo continúa. Todo queda en una bitácora.

> **Etiqueta del proyecto:** ejemplo educativo. Los sensores son ficticios y la "ejecución" es una simulación que no toca nada real.

---

## Qué aprenderás

| Idea | Dónde verla |
|---|---|
| Un **grafo de estados** con nodos y aristas condicionales | `agente_aprobacion/grafo.py` → `construir()` |
| **Pausar** un grafo y esperar a una persona con `interrupt()` | `grafo.py` → `decidir_humano()` |
| **Reanudar** con la decisión usando `Command(resume=...)` | `__main__.py` y `tests/test_grafo.py` |
| Un **ciclo** que vuelve a observar después de cada evento | `grafo.py` → las aristas de `ejecutar` y `descartar` |
| Probar un agente **sin** depender de un modelo de lenguaje | `tests/test_grafo.py` |

---

## Cómo funciona

```mermaid
flowchart LR
    O[Observar<br/>siguiente lectura] --> P{¿Fuera<br/>de límite?}
    P -->|no| O
    P -->|sí| Q[Proponer<br/>revisar sensor]
    Q --> C["Compuerta humana<br/>interrupt()"]
    C -->|aprobar| E[Ejecutar<br/>simulado]
    C -->|rechazar| D[Descartar]
    E --> O
    D --> O
    O -->|no hay más| Fin((Fin))
```

La pausa es lo importante: el grafo se **detiene** en `interrupt()`. Ninguna parte del código puede ejecutar la acción por su cuenta.

---

## Probarlo en 5 minutos

**Requisitos:** Python 3.11+ y [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/mateonuvnext/agente-aprobacion.git
cd agente-aprobacion

uv sync                                                        # instala LangGraph
uv run python -m agente_aprobacion --respuestas "aprobar,rechazar"   # sin intervención
uv run python -m agente_aprobacion                             # tú decides en la terminal
```

Con `--respuestas` verás el flujo completo de una vez. Sin esa opción, el programa te preguntará `¿aprobar? [aprobar/rechazar]` cada vez que proponga algo.

Al final verás la bitácora:

```text
 - observado: temp-almacen = 31.4 °C
 - propuesta: revisar_sensor sobre temp-almacen
 - decisión humana: aprobar
 - ejecutado (simulado): revisar_sensor sobre temp-almacen
 - propuesta descartada por la persona
```

### Correr las pruebas

```bash
uv run python -m unittest discover -s tests -t .
```

Deben salir 4 pruebas en verde.

---

## Conceptos clave

- **Agente:** un programa que observa, decide y actúa en un ciclo. Aquí la parte de "decidir" es una regla simple, pero el patrón sirve igual con un modelo de lenguaje.
- **Grafo de estados (LangGraph):** cada paso es un nodo, y las flechas dicen a qué paso sigue según el estado. Es más claro que un `while` con muchos `if`.
- **`interrupt()`:** una pausa que guarda el estado y espera. Cuando llega la respuesta, el grafo continúa desde ese punto.
- **Compuerta humana (*human-in-the-loop*):** un punto obligatorio donde una persona decide. Es el control más simple y más eficaz para reducir errores caros.
- **Bitácora:** la lista de todo lo que pasó. Sin ella no se puede auditar nada.

---

## Estructura

```
agente-aprobacion/
├── agente_aprobacion/
│   ├── grafo.py        # nodos, aristas y compuerta humana
│   └── __main__.py     # CLI con preguntas o respuestas predefinidas
├── tests/
│   └── test_grafo.py   # 4 pruebas: pausa, aprobar, rechazar, sin propuesta
├── pyproject.toml      # dependencia: langgraph
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Requisitos

| Equipo | ¿Funciona? | Notas |
|---|---|---|
| MacBook Air M3, 16 GB | Probado | No usa modelo de lenguaje |
| Windows 11 con Python 3.11+ | Debería | Usa `uv run python -m ...` igual |
| Linux con Python 3.11+ | Debería | Sin dependencias externas fuera de LangGraph |

**¿Quieres usar un modelo local?** La función `proponer()` es una regla simple. Puedes reemplazarla por una llamada a un modelo con [Ollama](https://ollama.com/) o [LM Studio](https://lmstudio.ai/). El resto del grafo no cambia, y esa es la ventaja de separar bien los pasos. Con un modelo de 4B, un Mac de 16 GB corre sin problema.

---

## Qué es y qué no es

- **Sí es:** una forma de ver cómo se construye un agente que no actúa solo.
- **No es:** un sistema de control industrial. No se conecta a ningún sensor ni a ningún actuador.
- **La aprobación** no tiene autenticación: quien escribe `aprobar` es quien decide. En un sistema real eso debe ser un usuario identificado.

---

## Contribuir

Te toca si quieres un ejemplo de otro dominio, una versión con un modelo local o una explicación más clara de algún nodo. Abre un *issue* primero.

## Licencia

[MIT](LICENSE) © 2026 Mateo Ramírez.
