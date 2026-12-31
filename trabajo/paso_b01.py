"""Paso, altura y regresión por tramos del lanzador independiente de Centrevila."""
import json
from collections import Counter
from math import atan2, cos, dist, floor, hypot, isfinite, sin
from pathlib import Path
import numpy as np


def interpolar(a, x, y):
    x = max(0, min(x, a.shape[1]-1.00001))
    y = max(0, min(y, a.shape[0]-1.00001))
    i, j = int(x), int(y)
    u, v = x-i, y-j
    return ((float(a[j, i])*(1-u)+float(a[j, i+1])*u)*(1-v)
            + (float(a[j+1, i])*(1-u)+float(a[j+1, i+1])*u)*v)


class Calles:
    def __init__(self, carpeta, diagnostico=False):
        with np.load(carpeta / "paso.npz") as datos:
            self.anillo = datos["diagnostico" if diagnostico else "anillo"]
            for k in ("paso", "sur", "mdt", "cotas"):
                setattr(self, k, datos[k])
        # Para cada franja horizontal se ensayan solo las aristas que la cruzan.
        self.aristas = {}
        puntos = self.anillo.tolist()
        for (x,y), (u,v) in zip(puntos, puntos[1:]):
            if y != v:
                for j in range(floor(min(y,v)), floor(max(y,v))+1):
                    self.aristas.setdefault(j, []).append((x,y,v,(u-x)/(v-y)))

    def dentro(self, x, y):
        interior = False
        for a,b,d,m in self.aristas.get(floor(y), ()):
            if (b>y) != (d>y) and x < a+(y-b)*m:
                interior = not interior
        return interior

    def libre(self, x, y):
        if not self.dentro(x,y):
            return False
        # Math.round de JavaScript redondea hacia +infinito en los empates.
        if y >= -250:
            return bool(self.paso[1000+floor(y*4+.5), 2064+floor(x*4+.5)])
        return bool(self.sur[floor((y+2080)*2+.5)-3570, floor((x+360)*2+.5)-490])

    def altura(self, x, y):
        z = interpolar(self.mdt, (x+600)/2-41, (y+250)/2)
        if y < -250:
            z = z*max(0,(y+315)/65) + interpolar(self.cotas, x+116, y+295)*.001
        return z

    def avanzar(self, x, y, angulo, frente, lado, longitud):
        longitud /= max(1, hypot(frente,lado))
        dx = (sin(angulo)*frente-cos(angulo)*lado)*longitud
        dy = (-cos(angulo)*frente-sin(angulo)*lado)*longitud
        # Junto al perímetro el paso intermedio por X puede salir de B01
        # aunque la diagonal esté dentro. Probar Y primero sin saltar celdas.
        if not self.dentro(x+dx, y) and self.libre(x, y+dy) and self.libre(x+dx, y+dy):
            return x+dx, y+dy
        if self.libre(x+dx, y):
            x += dx
        if self.libre(x, y+dy):
            y += dy
        return x, y


def caminar(calles, ruta):
    p = ruta[0]
    pasos = 0
    metros = salto = 0.
    fallo = None
    if not calles.libre(*p):
        fallo = "Origen ocupado"
    for destino in ruta[1:]:
        if fallo:
            break
        z = calles.altura(*p)
        while (resto := dist(p, destino)) > 1e-8:
            angulo = atan2(destino[0]-p[0], p[1]-destino[1])
            paso = min(.05, resto)
            q = calles.avanzar(*p, angulo, 1, 0, paso)
            nivel = calles.altura(*q)
            if not (calles.libre(*q) and isfinite(nivel)):
                raise ValueError(f"Posición inválida {q}")
            salto = max(salto, abs(nivel-z))
            avance = dist(p,q)
            metros += avance
            pasos += 1
            p, z = q, nivel
            if avance < paso-1e-10:
                fallo = "Paso recortado"
                break
    return dict(estado=fallo or "Completo", pasos=pasos, metros=metros, salto=salto,
                final=p, error=dist(p,ruta[-1]))


def verificar(calles, recortes=None):
    pruebas = Path(__file__).resolve().parents[1] / "explora/pruebas"
    tramos = json.loads((pruebas / "tramos-b01.json").read_bytes())
    desvios = {a["id"]: a["xy"] for a in json.loads((pruebas / "alternativas-b01.json").read_bytes())
               if a["tipo"] == "Desvío"}
    salida = {}
    for t in tramos:
        nombre, xy = t["id"], t["xy"]
        if recortes is not None and nombre not in recortes:
            continue
        if not nombre.startswith("B01-") or nombre in salida:
            raise ValueError(nombre)
        r = dict(acceso=t["acceso"], lote=t["lote"], resultado="Pendiente")
        if recortes is None and not all(calles.dentro(*p) for p in xy):
            r["resultado"] = "Perímetro"
        for tipo, ruta in [("Eje", xy), ("Desvío", desvios.get(nombre))]:
            if ruta is None:
                continue
            if ruta[0] != xy[0] or ruta[-1] != xy[-1]:
                raise ValueError("Extremos cambiados " + nombre)
            if recortes is not None:
                corte = recortes[nombre][tipo]
                if corte["originales"] != [ruta[0],ruta[-1]]:
                    raise ValueError("Recorte de otro eje " + nombre)
                r.setdefault("recortes",{})[tipo] = corte
                ruta = corte["xy"]
            r[tipo] = [caminar(calles, ruta), caminar(calles, ruta[::-1])]
            if all(p["estado"] == "Completo" and p["error"] <= 1e-8 for p in r[tipo]):
                r["resultado"] = tipo
                break
        salida[nombre] = r
    if len(salida) != (702 if recortes is None else len(recortes)):
        raise ValueError("Inventario incompleto")
    return dict(resumen=Counter(t["resultado"] for t in salida.values()), tramos=salida)
