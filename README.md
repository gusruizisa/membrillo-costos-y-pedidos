# Costos y pedidos para un emprendimiento de comida

Análisis de costos y app de pedidos que armé para **Membrillo**, un emprendimiento gastronómico de Tucumán, Argentina. Responde tres preguntas: qué deja cada producto, a qué precio conviene venderlo y cuánta plata propia hace falta para arrancar.

[![Pruebas](https://github.com/gusruizisa/membrillo-costos-y-pedidos/actions/workflows/pruebas.yml/badge.svg)](https://github.com/gusruizisa/membrillo-costos-y-pedidos/actions/workflows/pruebas.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab)
![Google Apps Script](https://img.shields.io/badge/Google%20Apps%20Script-4285f4)

> **In English:** Recipe costing, pricing and cash-flow analysis (Python, pandas) plus a mobile order-taking app (Google Apps Script) built for a small food business. All figures here are synthetic.

> [!IMPORTANT]
> **Los costos, las recetas, las ventas y los clientes de este repositorio son inventados.** El método es el que se usó en el negocio; los números reales no se publican. La app muestra los precios de una versión del menú público.

## Qué muestra el análisis

![Margen por producto: tres de nueve no llegan al objetivo](docs/graficos/margen.png)

- **Los platos que más facturan son los de menor margen.** El arrollado y la carne quedan en 26 %, contra un objetivo de 35 %.
- **Un solo insumo concentra el riesgo.** Si el pollo sube 20 % y no se tocan los precios, se pierde un 10 % de la ganancia.
- **Con margen positivo igual falta plata al principio.** La caja llega a $ 518.000 en contra antes de recuperarse.

**Qué recomendaría:** corregir los tres precios que no llegan, fijar de antemano a qué precio del pollo se vuelve a revisar el arrollado, y comprar por semana según los pedidos señados.

El detalle está en el [informe completo](docs/informe.md), que se genera solo a partir de los datos.

## Cómo se calcula

```
costo      = ingredientes + envase + energía + 5 % de reserva sobre ingredientes y envase
margen     = (precio − costo) / precio
recomendado = costo / (1 − margen objetivo), redondeado hacia arriba a $500
```

El costo no incluye el trabajo de quienes cocinan. Los precios de insumos sin confirmar con una compra quedan marcados.

## La app de pedidos

Los pedidos llegaban por WhatsApp y se pasaban a mano a una planilla. La app lee el mensaje, arma la comanda y la guarda en Google Sheets, que sigue siendo la única fuente de datos.

<table>
  <tr>
    <td width="33%"><img src="docs/capturas/mensaje.png" alt="Mensaje de WhatsApp convertido en productos, fecha y entrega"></td>
    <td width="33%"><img src="docs/capturas/pedidos.png" alt="Lista de pedidos por día, con saldo pendiente"></td>
    <td width="33%"><img src="docs/capturas/tablero.png" alt="Tablero con vendido, cobrado y qué cocinar"></td>
  </tr>
  <tr>
    <td>Lee el mensaje del cliente</td>
    <td>Pedidos por día y saldo</td>
    <td>Cobros y qué cocinar</td>
  </tr>
</table>

Evita que dos personas pisen el mismo pedido y ubica las columnas por su título, para que la planilla se pueda reordenar sin romper nada.

## Probarlo

```bash
git clone https://github.com/gusruizisa/membrillo-costos-y-pedidos.git
cd membrillo-costos-y-pedidos
pip install -r requirements.txt
python analisis.py          # vuelve a armar gráficos e informe
python analisis.py 0.40     # lo mismo, con 40 % de margen objetivo
```

Para ver la app, abrí `app-pedidos/Index.html` en el navegador: arranca en modo prueba, con pedidos de ejemplo.

```bash
python -m unittest discover -s pruebas     # costeo, precios y caja
node --test pruebas/*.mjs                  # lector de mensajes
```

## Archivos

| Archivo | Contenido |
|---|---|
| `costeo.py` | Costos, precio recomendado, sensibilidad y caja |
| `analisis.py` | Gráficos e informe |
| `generar_datos.py` | Inventa una temporada de ventas y compras, siempre igual |
| `datos/` | Insumos, recetas, productos, ventas y compras |
| `app-pedidos/` | App para Google Sheets (Apps Script) |

## Límites

- Si se aplican los precios recomendados, el informe supone que se vende lo mismo. Es un máximo, no un pronóstico.
- El lector de mensajes entiende los productos del menú. Lo que no reconoce lo avisa para cargarlo a mano.

## Créditos

Lo dirigí yo, [Gustavo Ruiz Isa](https://github.com/gusruizisa): relevé costos y compras, definí el método y los precios objetivo, y diseñé el circuito de pedidos. El código se escribió con asistencia de IA (Claude Code).

Se puede ver y ejecutar para evaluarlo; no es de uso libre. Ver [LICENSE](LICENSE).
