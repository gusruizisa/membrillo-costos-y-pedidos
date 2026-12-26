/**
 * Membrillo · App de pedidos
 * Escribe y lee la pestaña "Pedidos" de "Membrillo - Pedidos de fiestas".
 * Los productos y precios salen siempre de la pestaña "Productos".
 */

const HOJA_PEDIDOS = 'Pedidos';
const HOJA_PRODUCTOS = 'Productos';
const FILA_TITULOS = 3;         // fila con "Cliente", "Teléfono", ...
const FILA_PRESENTACION = 4;    // fila con "Cerveza x4", "Malbec x4", ...
const FILA_INICIO = 5;          // primera fila de pedidos
const FILA_PRIMER_PRODUCTO = 4; // en la pestaña Productos
const ESTADOS = ['Pendiente', 'En preparación', 'Listo', 'Entregado', 'Cancelado'];

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('Membrillo · Pedidos')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, viewport-fit=cover');
}

function libro_() {
  return SpreadsheetApp.getActiveSpreadsheet();
}

function normalizar_(texto) {
  return String(texto || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().trim();
}

/** Ubica cada columna de Pedidos por su título, para no depender de letras fijas. */
function columnas_(hoja) {
  const titulos = hoja.getRange(FILA_TITULOS, 1, 1, hoja.getLastColumn()).getValues()[0]
    .map(normalizar_);
  const buscar = (nombre) => {
    const i = titulos.indexOf(normalizar_(nombre));
    if (i < 0) throw new Error('No encuentro la columna "' + nombre + '" en la fila ' + FILA_TITULOS + ' de Pedidos.');
    return i + 1;
  };
  const c = {
    cliente: buscar('Cliente'),
    telefono: buscar('Teléfono'),
    fecha: buscar('Fecha de entrega'),
    hora: buscar('Hora'),
    estado: buscar('Estado'),
    entrega: buscar('Retira o envío'),
    direccion: buscar('Dirección'),
    envio: buscar('Costo de envío'),
    salsas: buscar('Salsas'),
    observaciones: buscar('Observaciones'),
    total: buscar('Total'),
    senaSugerida: buscar('Seña sugerida'),
    senaCobrada: buscar('Seña cobrada'),
    saldoCobrado: buscar('Saldo cobrado'),
    faltaCobrar: buscar('Falta cobrar'),
  };
  c.primerProducto = c.envio + 1;
  c.cantidadProductos = c.salsas - c.primerProducto;
  return c;
}

/** Todo lo que la app necesita para arrancar. */
function getDatos() {
  const ss = libro_();
  const hoja = ss.getSheetByName(HOJA_PEDIDOS);
  const c = columnas_(hoja);
  return {
    productos: productos_(ss, hoja, c),
    sena: senaPorcentaje_(ss),
    pedidos: pedidos_(ss, hoja, c),
    url: ss.getUrl(),
  };
}

/** Solo los pedidos, para refrescar las listas y los tableros. */
function getPedidos() {
  const ss = libro_();
  const hoja = ss.getSheetByName(HOJA_PEDIDOS);
  return { pedidos: pedidos_(ss, hoja, columnas_(hoja)) };
}

function productos_(ss, hoja, c) {
  const filas = ss.getSheetByName(HOJA_PRODUCTOS)
    .getRange(FILA_PRIMER_PRODUCTO, 1, c.cantidadProductos, 3).getValues();
  const cortos = hoja.getRange(FILA_PRESENTACION, c.primerProducto, 1, c.cantidadProductos).getDisplayValues()[0];
  return filas.map((f, i) => ({
    i: i,
    nombre: String(f[0]).trim(),
    presentacion: String(f[1]).trim(),
    corto: String(cortos[i] || '').trim(),
    precio: Number(f[2]) || 0,
  }));
}

/** "Seña que se pide" en la pestaña Productos (por defecto 50 %). */
function senaPorcentaje_(ss) {
  const prod = ss.getSheetByName(HOJA_PRODUCTOS);
  let sena = 0.5;
  prod.getRange(1, 1, prod.getLastRow(), 3).getValues().forEach((f) => {
    if (normalizar_(f[0]).indexOf('sena') === 0 && typeof f[2] === 'number') sena = f[2];
  });
  return sena;
}

function numero_(v) {
  if (typeof v === 'number') return v;
  const n = Number(String(v || '').replace(/[^\d,-]/g, '').replace(',', '.'));
  return isNaN(n) ? 0 : n;
}

function pedidos_(ss, hoja, c) {
  const ultima = hoja.getLastRow();
  if (ultima < FILA_INICIO) return [];
  const rango = hoja.getRange(FILA_INICIO, 1, ultima - FILA_INICIO + 1, c.faltaCobrar);
  const valores = rango.getValues();
  const textos = rango.getDisplayValues();
  const tz = ss.getSpreadsheetTimeZone();
  const lista = [];
  valores.forEach((f, k) => {
    const cliente = String(f[c.cliente - 1]).trim();
    if (!cliente) return;
    const t = textos[k];
    const fecha = f[c.fecha - 1];
    const cantidades = [];
    for (let i = 0; i < c.cantidadProductos; i++) cantidades.push(numero_(f[c.primerProducto - 1 + i]));
    lista.push({
      fila: FILA_INICIO + k,
      cliente: cliente,
      telefono: t[c.telefono - 1],
      fecha: fecha instanceof Date ? Utilities.formatDate(fecha, tz, 'yyyy-MM-dd') : '',
      hora: t[c.hora - 1],
      estado: String(f[c.estado - 1] || 'Pendiente'),
      entrega: String(f[c.entrega - 1] || ''),
      direccion: t[c.direccion - 1],
      envio: numero_(f[c.envio - 1]),
      cantidades: cantidades,
      salsas: t[c.salsas - 1],
      observaciones: t[c.observaciones - 1],
      total: numero_(f[c.total - 1]),
      senaCobrada: numero_(f[c.senaCobrada - 1]),
      saldoCobrado: f[c.saldoCobrado - 1] === true,
    });
  });
  return lista;
}

/**
 * Guarda un pedido nuevo en la primera fila libre de Pedidos.
 * pedido = { cliente, telefono, fecha:'yyyy-MM-dd'|'', hora:'HH:mm'|'', entrega:'Retira'|'Envío',
 *            direccion, envio, cantidades:[n por producto], salsas, observaciones, senaCobrada }
 */
function guardarPedido(pedido) {
  const cliente = String(pedido.cliente || '').trim();
  if (!cliente) throw new Error('Falta el nombre del cliente.');
  const cantidades = (pedido.cantidades || []).map((n) => Math.max(0, Math.round(Number(n) || 0)));
  if (!cantidades.some((n) => n > 0)) throw new Error('El pedido no tiene productos.');

  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const ss = libro_();
    const hoja = ss.getSheetByName(HOJA_PEDIDOS);
    const c = columnas_(hoja);
    if (cantidades.length !== c.cantidadProductos) {
      throw new Error('Cambió la lista de productos del Sheet. Recargá la app y volvé a cargar el pedido.');
    }

    // Primera fila con Cliente vacío
    const ultima = Math.max(hoja.getLastRow(), FILA_INICIO);
    const nombres = hoja.getRange(FILA_INICIO, c.cliente, ultima - FILA_INICIO + 1, 1).getValues();
    let fila = ultima + 1;
    for (let i = 0; i < nombres.length; i++) {
      if (String(nombres[i][0]).trim() === '') { fila = FILA_INICIO + i; break; }
    }

    // Si la fila no trae las fórmulas de Total, Seña sugerida y Falta cobrar, se copian de la de arriba
    if (fila > FILA_INICIO) {
      [c.total, c.senaSugerida, c.faltaCobrar].forEach((col) => {
        if (!hoja.getRange(fila, col).getFormula()) {
          hoja.getRange(fila - 1, col).copyTo(hoja.getRange(fila, col), SpreadsheetApp.CopyPasteType.PASTE_FORMULA, false);
        }
      });
      if (hoja.getRange(fila, c.saldoCobrado).getDataValidation() === null) {
        hoja.getRange(fila, c.saldoCobrado).insertCheckboxes();
      }
    }

    const datos = new Array(c.observaciones).fill('');
    datos[c.cliente - 1] = cliente;
    datos[c.telefono - 1] = String(pedido.telefono || '').trim();
    if (pedido.fecha) {
      // Medianoche en la zona horaria del Sheet: así la fecha es igual a una escrita a mano
      // y la pestaña Producción la agrupa en la misma columna.
      datos[c.fecha - 1] = Utilities.parseDate(pedido.fecha, ss.getSpreadsheetTimeZone(), 'yyyy-MM-dd');
    }
    datos[c.hora - 1] = pedido.hora ? pedido.hora : '';
    datos[c.estado - 1] = 'Pendiente';
    const envio = pedido.entrega === 'Envío';
    datos[c.entrega - 1] = envio ? 'Envío' : 'Retira';
    datos[c.direccion - 1] = envio ? String(pedido.direccion || '').trim() : '';
    datos[c.envio - 1] = envio && Number(pedido.envio) > 0 ? Number(pedido.envio) : '';
    cantidades.forEach((n, i) => { datos[c.primerProducto - 1 + i] = n > 0 ? n : ''; });
    datos[c.salsas - 1] = String(pedido.salsas || '').trim();
    datos[c.observaciones - 1] = String(pedido.observaciones || '').trim();

    hoja.getRange(fila, 1, 1, datos.length).setValues([datos]);

    const celdaFecha = hoja.getRange(fila, c.fecha);
    if (pedido.fecha && /^(General|)$/.test(celdaFecha.getNumberFormat())) celdaFecha.setNumberFormat('dd/mm/yyyy');
    if (pedido.hora) hoja.getRange(fila, c.hora).setNumberFormat('HH:mm');

    const sena = Number(pedido.senaCobrada) || 0;
    if (sena > 0) hoja.getRange(fila, c.senaCobrada).setValue(sena);

    SpreadsheetApp.flush();
    return {
      fila: fila,
      total: numero_(hoja.getRange(fila, c.total).getValue()),
      pedidos: pedidos_(ss, hoja, c),
    };
  } finally {
    lock.releaseLock();
  }
}

/**
 * Cambia estado y cobro de un pedido ya cargado.
 * cambios = { fila, cliente, estado?, senaCobrada?, saldoCobrado? }
 * Se controla que en esa fila siga el mismo cliente, por si alguien movió filas en el Sheet.
 */
function actualizarPedido(cambios) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const ss = libro_();
    const hoja = ss.getSheetByName(HOJA_PEDIDOS);
    const c = columnas_(hoja);
    const fila = Number(cambios.fila);
    if (!(fila >= FILA_INICIO)) throw new Error('Pedido inválido.');
    const actual = String(hoja.getRange(fila, c.cliente).getValue()).trim();
    if (actual !== String(cambios.cliente || '').trim()) {
      throw new Error('En el Sheet cambió ese pedido (ahora la fila ' + fila + ' es de "' + actual + '"). Actualizá la lista y probá de nuevo.');
    }
    if (cambios.estado !== undefined) {
      if (ESTADOS.indexOf(cambios.estado) < 0) throw new Error('Estado desconocido: ' + cambios.estado);
      hoja.getRange(fila, c.estado).setValue(cambios.estado);
    }
    if (cambios.senaCobrada !== undefined) {
      const s = Number(cambios.senaCobrada) || 0;
      hoja.getRange(fila, c.senaCobrada).setValue(s > 0 ? s : '');
    }
    if (cambios.saldoCobrado !== undefined) {
      hoja.getRange(fila, c.saldoCobrado).setValue(cambios.saldoCobrado === true);
    }
    SpreadsheetApp.flush();
    return { pedidos: pedidos_(ss, hoja, c) };
  } finally {
    lock.releaseLock();
  }
}
