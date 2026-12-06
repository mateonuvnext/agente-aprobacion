import unittest

from langgraph.types import Command

from agente_aprobacion.grafo import construir, estado_inicial

EVENTO_FUERA = [{"sensor": "s1", "lectura": 40.0, "limite": 30.0, "unidad": "°C"}]


class GrafoTest(unittest.TestCase):
    def test_se_pausa_y_no_ejecuta_sin_aprobacion(self):
        g = construir()
        cfg = {"configurable": {"thread_id": "t1"}}
        r = g.invoke(estado_inicial(EVENTO_FUERA), cfg)
        self.assertIn("__interrupt__", r)
        self.assertFalse(any("ejecutado" in b for b in g.get_state(cfg).values["bitacora"]))

    def test_aprobar_ejecuta_en_simulacion(self):
        g = construir()
        cfg = {"configurable": {"thread_id": "t2"}}
        g.invoke(estado_inicial(EVENTO_FUERA), cfg)
        r = g.invoke(Command(resume="aprobar"), cfg)
        self.assertTrue(any("ejecutado (simulado)" in b for b in r["bitacora"]))

    def test_rechazar_descarta(self):
        g = construir()
        cfg = {"configurable": {"thread_id": "t3"}}
        g.invoke(estado_inicial(EVENTO_FUERA), cfg)
        r = g.invoke(Command(resume="rechazar"), cfg)
        self.assertTrue(any("descartada" in b for b in r["bitacora"]))
        self.assertFalse(any("ejecutado" in b for b in r["bitacora"]))

    def test_sin_propuesta_no_pregunta_a_nadie(self):
        g = construir()
        cfg = {"configurable": {"thread_id": "t4"}}
        dentro = [{"sensor": "s1", "lectura": 20.0, "limite": 30.0, "unidad": "°C"}]
        r = g.invoke(estado_inicial(dentro), cfg)
        self.assertNotIn("__interrupt__", r)


if __name__ == "__main__":
    unittest.main()
