# Informe de la temporada

> Generado por `analisis.py`. **Todos los datos son inventados.**

| Vendido | Ganancia estimada | Margen | Pedidos | Mayor saldo en contra |
|---|---|---|---|---|
| $ 2.343.500 | $ 833.655 | 36% | 90 | -$ 518.000 (13/11) |

## Resultado por producto

Margen objetivo: 35%. El precio recomendado es el mínimo que lo cumple, redondeado hacia arriba a $500.

| Producto | Costo | Precio | Margen | Recomendado | Unidades | Ganancia |
|---|---|---|---|---|---|---|
| Arrollado de pollo | $ 27.951 | $ 38.000 | 26,4% | $ 43.500 | 24 | $ 241.170 |
| Focaccia grande | $ 4.580 | $ 9.000 | 49,1% | sin cambio | 26 | $ 114.914 |
| Puré de garbanzos 350 g | $ 1.570 | $ 4.500 | 65,1% | sin cambio | 33 | $ 96.674 |
| Carne braseada para 4 | $ 21.337 | $ 29.000 | 26,4% | $ 33.000 | 12 | $ 91.956 |
| Berenjenas 350 ml | $ 3.177 | $ 5.500 | 42,2% | sin cambio | 27 | $ 62.721 |
| Porotos 880 ml | $ 5.966 | $ 11.000 | 45,8% | sin cambio | 12 | $ 60.411 |
| Berenjenas 880 ml | $ 6.585 | $ 11.500 | 42,7% | sin cambio | 12 | $ 58.980 |
| Aceitunas 350 ml | $ 3.843 | $ 6.500 | 40,9% | sin cambio | 22 | $ 58.448 |
| Porotos 350 ml | $ 2.939 | $ 4.500 | 34,7% | $ 5.000 | 31 | $ 48.382 |

Con los precios recomendados y las mismas ventas, la ganancia subiría $ 195.500. Es un máximo: no contempla que se venda menos por el aumento.

![Margen por producto](graficos/margen.png)

## Riesgo por insumo

![Impacto de una suba de precio por insumo](graficos/sensibilidad.png)

## Caja

![Saldo de caja acumulado](graficos/caja.png)

## Qué no incluye

- El trabajo de quienes cocinan: tiene que salir de la ganancia.
- El sobrante de mercadería: aparece en la caja, pero no en el costo de lo vendido.
- Precios sin confirmar con una compra: aceite de oliva, frasco grande, caja.
