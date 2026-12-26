"""Costeo por receta: cuánto cuesta cada producto, qué deja y a qué precio conviene venderlo."""
import math
from pathlib import Path

import pandas as pd

DATOS = Path(__file__).parent / "datos"
RESERVA = 0.05  # sobre ingredientes y envase: mermas y diferencias de peso
REDONDEO = 500  # los precios se publican en múltiplos de $500


def cargar(carpeta=DATOS):
    """Devuelve insumos, productos y recetas."""
    return tuple(pd.read_csv(Path(carpeta) / f"{n}.csv") for n in ("insumos", "productos", "recetas"))


def costos(insumos, productos, recetas):
    """Una fila por producto, con el costo abierto y el margen sobre el precio."""
    precio = insumos.set_index("insumo")["precio"]
    usados = set(recetas["insumo"]) | set(productos["envase"])
    faltan = usados - set(precio.index)
    if faltan:
        raise ValueError(f"Falta el precio de: {', '.join(sorted(faltan))}")
    sin_receta = set(productos["receta"]) - set(recetas["receta"])
    if sin_receta:
        raise ValueError(f"Falta la receta de: {', '.join(sorted(sin_receta))}")

    por_receta = (recetas["cantidad"] * recetas["insumo"].map(precio)).groupby(recetas["receta"]).sum()
    t = productos[["producto", "precio"]].copy()
    t["ingredientes"] = productos["receta"].map(por_receta) * productos["factor"]
    t["envase"] = productos["envase"].map(precio)
    t["energia"] = productos["energia"]
    t["reserva"] = RESERVA * (t["ingredientes"] + t["envase"])
    t["costo"] = t[["ingredientes", "envase", "energia", "reserva"]].sum(axis=1)
    t["ganancia"] = t["precio"] - t["costo"]
    t["margen"] = t["ganancia"] / t["precio"]
    return t


def precio_recomendado(costo, precio, margen):
    """El precio actual si ya cumple el margen. Si no, el mínimo que lo cumple, redondeado hacia arriba."""
    if not 0 <= margen < 1:
        raise ValueError("El margen objetivo tiene que estar entre 0 y 1")
    if precio > 0 and (precio - costo) / precio >= margen:
        return precio
    return math.ceil(costo / (1 - margen) / REDONDEO) * REDONDEO


def sensibilidad(insumos, productos, recetas, unidades, suba=0.20):
    """Cuánta ganancia se pierde en el período si cada insumo sube, de a uno y sin tocar los precios."""
    base = costos(insumos, productos, recetas).set_index("producto")["costo"]
    perdida = {}
    for insumo in insumos["insumo"]:
        nuevos = insumos.assign(precio=insumos["precio"].where(insumos["insumo"] != insumo, insumos["precio"] * (1 + suba)))
        costo = costos(nuevos, productos, recetas).set_index("producto")["costo"]
        perdida[insumo] = ((costo - base) * unidades.reindex(base.index, fill_value=0)).sum()
    return pd.Series(perdida).sort_values(ascending=False)


def caja_diaria(ventas, compras):
    """Saldo acumulado por día: entra la mitad al reservar y el resto al entregar; salen las compras."""
    importe = ventas["unidades"] * ventas["precio"]
    movimientos = pd.concat([
        pd.Series((importe / 2).values, index=pd.to_datetime(ventas["fecha_reserva"])),
        pd.Series((importe / 2).values, index=pd.to_datetime(ventas["fecha_entrega"])),
        pd.Series(-compras["monto"].values, index=pd.to_datetime(compras["fecha"])),
    ])
    return movimientos.groupby(level=0).sum().asfreq("D", fill_value=0).cumsum()
