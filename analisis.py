"""Arma los gráficos y el informe (docs/informe.md) a partir de los datos.

    python analisis.py [margen_objetivo]     por ejemplo: python analisis.py 0.40
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from costeo import DATOS, caja_diaria, cargar, costos, precio_recomendado, sensibilidad

DOCS = Path(__file__).parent / "docs"
COLOR, APAGADO, TINTA, TINTA_2, GRILLA = "#257de0", "#b9c0c8", "#191919", "#666666", "#e6e6e6"
SUBA = 0.20


def pesos(n):
    return f"{'-' if n < 0 else ''}$ {abs(n):,.0f}".replace(",", ".")


def lienzo(titulo, bajada, alto):
    fig, eje = plt.subplots(figsize=(9, alto), dpi=160)
    fig.text(0.02, 0.965, titulo, fontsize=14, fontweight="bold", color=TINTA, va="top")
    fig.text(0.02, 0.965 - 0.32 / alto, bajada + " Datos inventados.", fontsize=10, color=TINTA_2, va="top")
    for borde in eje.spines.values():
        borde.set_visible(False)
    eje.tick_params(length=0, labelcolor=TINTA, labelsize=10)
    return fig, eje


def guardar(fig, nombre, alto):
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.75 / alto))
    fig.savefig(DOCS / "graficos" / nombre, facecolor="white")
    plt.close(fig)


def grafico_margen(t, objetivo):
    t = t.sort_values("margen")
    bajos = int((t["margen"] < objetivo).sum())
    fig, eje = lienzo(f"{bajos} de {len(t)} productos no llegan al margen objetivo",
                      f"Margen sobre el precio de venta. La línea marca el objetivo de {objetivo:.0%}.", 4.6)
    barras = eje.barh(t["producto"], t["margen"], height=0.55, color=[COLOR if m < objetivo else APAGADO for m in t["margen"]])
    eje.bar_label(barras, [f"{m:.0%}" if m >= objetivo or round(m, 2) < objetivo else f"{m:.1%}".replace(".", ",") for m in t["margen"]],
                  padding=5, fontsize=10, color=TINTA)
    eje.axvline(objetivo, color=TINTA, linewidth=1, linestyle=(0, (4, 3)))
    eje.set_xticks([])
    guardar(fig, "margen.png", 4.6)


def grafico_sensibilidad(perdida, ganancia):
    p = perdida.head(6).sort_values()
    fig, eje = lienzo(f"{p.index[-1].capitalize()}: el insumo que más mueve la ganancia",
                      f"Ganancia que se pierde en la temporada si el insumo sube {SUBA:.0%} y no se tocan los precios.", 3.7)
    barras = eje.barh([i.capitalize() for i in p.index], p.values, height=0.55, color=COLOR)
    eje.bar_label(barras, [f"{pesos(v)}  ({v / ganancia:.0%})" for v in p.values], padding=5, fontsize=10, color=TINTA)
    eje.set_xticks([])
    eje.set_xlim(0, p.max() * 1.22)
    guardar(fig, "sensibilidad.png", 3.7)


def grafico_caja(saldo):
    minimo, dia = saldo.min(), saldo.idxmin()
    fig, eje = lienzo(f"Hicieron falta {pesos(-minimo)} propios para arrancar",
                      "Saldo de caja acumulado: lo cobrado menos lo gastado.", 4)
    eje.plot(saldo.index, saldo.values, color=COLOR, linewidth=2)
    eje.axhline(0, color=TINTA_2, linewidth=1)
    fin = saldo.index[-1]
    for x, y, abajo in [(dia, minimo, True), (fin, saldo.iloc[-1], False)]:
        eje.plot(x, y, "o", color=COLOR, markersize=8, markeredgecolor="white", markeredgewidth=2)
        eje.annotate(f"{pesos(y)}\n{x:%d/%m}", (x, y), xytext=(0, -12 if abajo else 10), textcoords="offset points",
                     ha="center", va="top" if abajo else "bottom", fontsize=10, color=TINTA,
                     bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    eje.grid(axis="y", color=GRILLA, linewidth=0.8)
    eje.set_axisbelow(True)
    eje.set_ylim(minimo * 1.35, max(saldo.max() * 1.6, 1))
    eje.yaxis.set_major_formatter(lambda v, _: pesos(v))
    eje.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d/%m"))
    guardar(fig, "caja.png", 4)


def main():
    objetivo = float(sys.argv[1]) if len(sys.argv) > 1 else 0.35
    insumos, productos, recetas = cargar()
    ventas, compras = pd.read_csv(DATOS / "ventas.csv"), pd.read_csv(DATOS / "compras.csv")
    t = costos(insumos, productos, recetas)
    t["recomendado"] = [precio_recomendado(c, p, objetivo) for c, p in zip(t["costo"], t["precio"])]
    t["unidades"] = t["producto"].map(ventas.groupby("producto")["unidades"].sum()).fillna(0).astype(int)
    t["total"] = t["unidades"] * t["ganancia"]
    vendido, ganancia = (t["unidades"] * t["precio"]).sum(), t["total"].sum()
    perdida = sensibilidad(insumos, productos, recetas, t.set_index("producto")["unidades"], SUBA)
    saldo = caja_diaria(ventas, compras)
    mejora = (t["unidades"] * (t["recomendado"] - t["precio"])).sum()

    (DOCS / "graficos").mkdir(parents=True, exist_ok=True)
    grafico_margen(t, objetivo)
    grafico_sensibilidad(perdida, ganancia)
    grafico_caja(saldo)

    filas = "\n".join(
        "| " + " | ".join([f.producto, pesos(f.costo), pesos(f.precio), f"{f.margen:.1%}".replace(".", ","),
                           pesos(f.recomendado) if f.recomendado != f.precio else "sin cambio", str(f.unidades), pesos(f.total)]) + " |"
        for f in t.sort_values("total", ascending=False).itertuples())
    dudosos = ", ".join(insumos.loc[insumos["confirmado"] == "no", "insumo"])
    (DOCS / "informe.md").write_text(f"""# Informe de la temporada

> Generado por `analisis.py`. **Todos los datos son inventados.**

| Vendido | Ganancia estimada | Margen | Pedidos | Mayor saldo en contra |
|---|---|---|---|---|
| {pesos(vendido)} | {pesos(ganancia)} | {ganancia / vendido:.0%} | {ventas['pedido'].nunique()} | {pesos(saldo.min())} ({saldo.idxmin():%d/%m}) |

## Resultado por producto

Margen objetivo: {objetivo:.0%}. El precio recomendado es el mínimo que lo cumple, redondeado hacia arriba a $500.

| Producto | Costo | Precio | Margen | Recomendado | Unidades | Ganancia |
|---|---|---|---|---|---|---|
{filas}

Con los precios recomendados y las mismas ventas, la ganancia subiría {pesos(mejora)}. Es un máximo: no contempla que se venda menos por el aumento.

![Margen por producto](graficos/margen.png)

## Riesgo por insumo

![Impacto de una suba de precio por insumo](graficos/sensibilidad.png)

## Caja

![Saldo de caja acumulado](graficos/caja.png)

## Qué no incluye

- El trabajo de quienes cocinan: tiene que salir de la ganancia.
- El sobrante de mercadería: aparece en la caja, pero no en el costo de lo vendido.
- Precios sin confirmar con una compra: {dudosos}.
""", encoding="utf-8", newline="\n")
    print(f"Vendido {pesos(vendido)} · ganancia {pesos(ganancia)} · informe en docs/informe.md")


if __name__ == "__main__":
    main()
