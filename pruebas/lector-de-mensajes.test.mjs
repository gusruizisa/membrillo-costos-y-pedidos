// Prueba el lector de mensajes tal como está en la app, sin copiarlo: lo recorta de Index.html.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const html = readFileSync(new URL('../app-pedidos/Index.html', import.meta.url), 'utf8')
const entre = (desde, hasta) => {
  const a = html.indexOf(desde), b = html.indexOf(hasta, a)
  assert.ok(a >= 0 && b > a, `No encontré «${desde}» en Index.html`)
  return html.slice(a, b)
}
const { reconocer, leerHora } = new Function(`
  ${entre('function norm(t)', 'function primeraMin')}
  ${entre('var P = [', 'function dia(n)')}
  var datos = { productos: P };
  ${entre('var NUMEROS', 'function proximoDia')}
  ${entre('function leerHora', 'function leerMensaje')}
  return { reconocer, leerHora };`)()

const casos = [
  ['2 berenjenas de 350', 2, 'Berenjenas en escabeche', '350 ml'],
  ['una focaccia grande para el viernes a las 20', 1, 'Focaccia', 'Grande'],
  ['tres focaccias para el 24', 3, 'Focaccia', 'Individual'],
  ['1 bondiola al malbec para 10 personas', 1, 'Bondiola al Malbec', 'Malbec x10'],
  ['bondiola a la cerveza para el 10/1', 1, 'Bondiola a la cerveza', 'Cerveza x4'],
  ['4 pures de garbanzo de 500 tipo 21:30', 4, 'Puré de garbanzos', '500 g'],
  ['un pack de 4 focaccias', 1, 'Focaccia', 'Pack x4'],
  ['matambre 13 hs', 1, 'Matambre arrollado', 'Unidades'],
]
for (const [mensaje, cantidad, nombre, corto] of casos) {
  test(mensaje, () => {
    const r = reconocer(mensaje)
    assert.deepEqual([r.q, r.p.nombre, r.p.corto], [cantidad, nombre, corto])
  })
}
test('lo que no es un producto no se inventa', () => assert.equal(reconocer('hola, ¿cómo están?'), null))
test('la hora se sigue leyendo', () => assert.equal(leerHora('para el viernes a las 20'), '20:00'))
