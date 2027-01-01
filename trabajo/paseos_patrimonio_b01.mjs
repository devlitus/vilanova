/** Mantiene las marcas sobre la polilínea ensayada incluso al desviarse el jugador.
 * La posición proyectada recorta el tramo recorrido sin unirlo al jugador.
 */
export function seguirPaseo(paseo, jugador) {
  const {puntos} = paseo
  let mejor = Infinity, inicio, indice
  for (let i = 1; i < puntos.length; i++) {
    const a = puntos[i - 1], b = puntos[i]
    const dx = b.x - a.x, dy = b.y - a.y
    const t = Math.max(0, Math.min(1,
      ((jugador.x - a.x) * dx + (jugador.y - a.y) * dy) / (dx * dx + dy * dy)))
    const x = a.x + dx * t, y = a.y + dy * t
    const distancia = Math.hypot(jugador.x - x, jugador.y - y)
    if (distancia < mejor) {
      mejor = distancia
      inicio = {x, y}
      indice = t === 1 ? i + 1 : i
    }
  }
  // Si el jugador sobrepasa el último vértice, dejamos visible la llegada.
  const corners = indice === puntos.length ? puntos.slice(-2) : [inicio, ...puntos.slice(indice)]
  let length = 0
  for (let i = 1; i < corners.length; i++) {
    length += Math.hypot(corners[i].x - corners[i - 1].x, corners[i].y - corners[i - 1].y)
  }
  return {corners, length, desvio: mejor}
}

export function menuPatrimonio(lista, paseos, enVila, iniciar) {
  lista.replaceChildren()
  for (const paseo of paseos) {
    const fila = document.createElement('div')
    fila.className = 'row'
    const titulo = document.createElement('b')
    const ficha = document.createElement('small')
    ficha.textContent = paseo.ref + ' · ' + Math.ceil(paseo.metros) + ' m'
    const calle = document.createElement('span')
    calle.textContent = paseo.via
    titulo.append(ficha, paseo.name, calle)
    const boton = document.createElement('button')
    boton.dataset.patrimonio = paseo.ref
    boton.className = 'gold'
    boton.textContent = enVila ? 'Ruta a pie' : 'Salir desde la Vila'
    boton.setAttribute('aria-label', boton.textContent + ' · ' + paseo.name)
    boton.onclick = () => iniciar(paseo)
    fila.append(titulo, boton)
    lista.append(fila)
  }
}
