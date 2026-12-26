"""Inventa las ventas y las compras de una temporada. Con la misma semilla, siempre da lo mismo.

    python generar_datos.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from costeo import cargar, costos

DATOS = Path(__file__).parent / "datos"
INICIO = date(2026, 11, 1)
DIAS = 45
# Cuánto se pide cada producto, de más a menos
PESOS = {
    "Berenjenas 350 ml": 9, "Berenjenas 880 ml": 4, "Porotos 350 ml": 7, "Porotos 880 ml": 3, "Aceitunas 350 ml": 6,
    "Puré de garbanzos 350 g": 7, "Focaccia grande": 6, "Carne braseada para 4": 4, "Arrollado de pollo": 5,
}


def escribir(nombre, titulos, filas):
    with open(DATOS / nombre, "w", newline="", encoding="utf-8") as f:
        salida = csv.writer(f, lineterminator="\n")
        salida.writerow(titulos)
        salida.writerows(filas)


def main():
    azar = random.Random(2026)
    precios = cargar()[1].set_index("producto")["precio"]
    costo = costos(*cargar()).set_index("producto")["costo"]

    ventas, gasto_semanal = [], {}
    for pedido in range(1, 91):
        # Los pedidos se concentran hacia el final, cerca de las fiestas
        entrega = INICIO + timedelta(days=round(DIAS * azar.random() ** 0.6))
        for producto in azar.choices(list(PESOS), weights=list(PESOS.values()), k=azar.choice([1, 1, 2, 2, 3])):
            unidades = azar.choice([1, 1, 1, 2])
            # La mitad se cobra al reservar, el resto a la entrega
            ventas.append([pedido, entrega - timedelta(days=azar.randint(2, 6)), entrega, producto, unidades, precios[producto]])
            semana = (entrega - INICIO).days // 7
            gasto_semanal[semana] = gasto_semanal.get(semana, 0) + costo[producto] * unidades
    ventas.sort(key=lambda v: (v[1], v[0]))
    escribir("ventas.csv", ["pedido", "fecha_reserva", "fecha_entrega", "producto", "unidades", "precio"], ventas)

    # Equipamiento al empezar, y cada semana la mercadería de la siguiente con algo de sobrante
    compras = [[INICIO - timedelta(days=5), "Envases y utensilios", 260000], [INICIO - timedelta(days=3), "Etiquetas", 70000]]
    for semana, gasto in sorted(gasto_semanal.items()):
        compras.append([INICIO + timedelta(days=7 * semana - 2), "Mercadería de la semana", round(gasto * azar.uniform(1.05, 1.2), -2)])
    escribir("compras.csv", ["fecha", "detalle", "monto"], compras)
    print(f"{len(ventas)} renglones de venta y {len(compras)} compras")


if __name__ == "__main__":
    main()
