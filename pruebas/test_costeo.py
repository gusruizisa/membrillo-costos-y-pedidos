import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent))
from costeo import DATOS, caja_diaria, cargar, costos, precio_recomendado, sensibilidad


def ejemplo():
    insumos = pd.DataFrame({"insumo": ["harina", "caja"], "precio": [1000, 500]})
    productos = pd.DataFrame({"producto": ["Pan", "Pan doble"], "receta": ["Pan", "Pan"], "factor": [1, 2],
                              "envase": ["caja", "caja"], "energia": [100, 100], "precio": [2000, 4000]})
    recetas = pd.DataFrame({"receta": ["Pan"], "insumo": ["harina"], "cantidad": [0.5]})
    return insumos, productos, recetas


class Costos(unittest.TestCase):
    def test_cuenta_hecha_a_mano(self):
        # 500 de harina + 500 de caja + 100 de energía + 5 % de 1.000
        self.assertAlmostEqual(costos(*ejemplo())["costo"][0], 1150)

    def test_el_tamano_multiplica_la_receta_pero_no_el_envase(self):
        # 1.000 de harina + 500 de caja + 100 + 5 % de 1.500
        self.assertAlmostEqual(costos(*ejemplo())["costo"][1], 1675)

    def test_si_falta_un_precio_avisa_cual(self):
        insumos, productos, recetas = ejemplo()
        with self.assertRaisesRegex(ValueError, "harina"):
            costos(insumos[insumos["insumo"] != "harina"], productos, recetas)

    def test_si_falta_una_receta_avisa_cual(self):
        insumos, productos, recetas = ejemplo()
        with self.assertRaisesRegex(ValueError, "Torta"):
            costos(insumos, productos.assign(receta=["Pan", "Torta"]), recetas)


class Precio(unittest.TestCase):
    def test_si_ya_cumple_no_cambia(self):
        self.assertEqual(precio_recomendado(650, 1000, 0.35), 1000)

    def test_redondea_hacia_arriba_y_cumple_el_margen(self):
        for costo in range(500, 40000, 777):
            precio = precio_recomendado(costo, 0, 0.35)
            self.assertEqual(precio % 500, 0)
            self.assertGreaterEqual((precio - costo) / precio, 0.35)
            self.assertLess((precio - 500 - costo) / max(precio - 500, 1), 0.35)

    def test_rechaza_un_margen_imposible(self):
        with self.assertRaises(ValueError):
            precio_recomendado(100, 100, 1)


class Analisis(unittest.TestCase):
    def test_sensibilidad(self):
        # La harina sube 20 %: $100 por pan, más la reserva del 5 %, por 10 panes
        perdida = sensibilidad(*ejemplo(), pd.Series({"Pan": 10}))
        self.assertAlmostEqual(perdida["harina"], 1050)

    def test_la_caja_termina_en_lo_vendido_menos_lo_gastado(self):
        ventas, compras = pd.read_csv(DATOS / "ventas.csv"), pd.read_csv(DATOS / "compras.csv")
        saldo = caja_diaria(ventas, compras)
        self.assertAlmostEqual(saldo.iloc[-1], (ventas["unidades"] * ventas["precio"]).sum() - compras["monto"].sum())

    def test_los_datos_de_ejemplo_estan_completos(self):
        insumos, productos, recetas = cargar()
        self.assertFalse(costos(insumos, productos, recetas).isna().any().any())
        vendidos = set(pd.read_csv(DATOS / "ventas.csv")["producto"])
        self.assertLessEqual(vendidos, set(productos["producto"]))


if __name__ == "__main__":
    unittest.main()
