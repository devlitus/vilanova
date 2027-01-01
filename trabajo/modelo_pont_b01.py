"""Hipótesis geométrica del Pont del Nin. Coordenadas de Explora en metros."""
from math import asin, cos, sin, pi
import numpy as np

# Esquinas SO, SE, NE, NO de 3349309CF9634N_part3 en el paquete barrio.
BASE = [(23.6321125,318.3823242), (27.7161064,318.2120972),
        (26.5499763,322.6966553), (23.4876041,322.7818298)]
Y, Z = 320.40, 3.86
TECHO = 12.8626022 - Z
CAL = (221,196,157)
JUNTA = (132,116,94)
PIEDRA = [(212,193,160),(199,177,142),(224,205,172),(201,185,158),(217,192,158)]
HIERRO = (47,51,48)


def portal():
    v, f, c = [], [], []

    def panel(a,b,d,e,color):
        i = len(v)
        v.extend((a,b,d,e))
        f.extend(((i,i+1,i+2),(i,i+2,i+3)))
        c.extend((color,color))

    # Las secciones se extruyen en X hasta un encuentro a un metro de la boca este.
    # u es distancia sobre el frente, t es el desplazamiento longitudinal hacia fuera.
    def frente(este):
        (ax,ay), (bx,by) = (BASE[1],BASE[2]) if este else (BASE[0],BASE[3])
        m = (bx-ax)/(by-ay)
        s = 1 if este else -1
        k = s/(1+m*m)**.5
        lo,hi = sorted(((ay-Y)/k,(by-Y)/k))

        def punto(u,h,t=0):
            y = Y+k*u
            return (ax+m*(y-ay)+s*t,y,Z+h)

        def fondo(u,h):
            if este:
                return punto(u,h,-1)
            x,y,z = punto(u,h)
            (x0,y0),(x1,y1) = BASE[1:3]
            return (x0+(x1-x0)*(y-y0)/(y1-y0)-1,y,z)

        def pared(a,b,h,j,t,color):
            panel(punto(a,h,t),punto(b,h,t),punto(b,j,t),punto(a,j,t),color)

        def caja(a,b,h,j,t,d,color):
            p = [(a,h),(b,h),(b,j),(a,j)]
            pared(a,b,h,j,d,color)
            pared(b,a,h,j,t,color)
            for u,w in zip(p,p[1:]+p[:1]):
                panel(punto(*u,t),punto(*w,t),punto(*w,d),punto(*u,d),color)

        # Dos perfiles circulares. El oeste es también la sección de la bóveda.
        ancho,arranque,flecha,n = (1.39,1.90,1.39,15) if este else (1.69,2.86,.67,10)
        radio = (ancho**2+flecha**2)/(2*flecha)
        centro = arranque+flecha-radio
        alfa = pi/2 if este else asin(ancho/radio)

        def arco(i,espesor=0):
            ang = (2*i/(n*4)-1)*alfa
            r = radio+espesor
            return r*sin(ang),centro+r*cos(ang)

        pared(lo,-ancho,-.65,4.2,0,JUNTA)
        pared(ancho,hi,-.65,4.2,0,JUNTA)
        pared(lo,hi,4.2,TECHO-.85,0,CAL)
        if este:
            # Hombros y tímpano interior, vistos desde la bóveda de Sant Antoni.
            for a,b in [(lo,-ancho),(ancho,hi)]:
                pared(b,a,-.65,4.2,-1,(163,143,114))
        for i in range(4*n):
            a,b = arco(i),arco(i+1)
            panel(punto(*a),punto(*b),punto(b[0],4.2),punto(a[0],4.2),CAL)
            if este:
                panel(fondo(*b),fondo(*a),fondo(a[0],4.2),fondo(b[0],4.2),(157,137,111))
            panel(fondo(*a),fondo(*b),punto(*b),punto(*a),(173,153,124) if este else (161,140,111))
            # Dovelas con juntas abiertas y caras de intradós independientes.
            j = i//4
            color = PIEDRA[(j*3+j//4)%len(PIEDRA)]
            t = .058+.006*(j%3)
            e = .35 if este else .27
            p,q = i+(.035 if i%4==0 else 0), i+1-(.035 if i%4==3 else 0)
            aa,bb,cc,dd = arco(p),arco(q),arco(q,e),arco(p,e)
            panel(punto(*aa,t),punto(*bb,t),punto(*cc,t),punto(*dd,t),color)
            for k0,(u,w) in enumerate([(aa,bb),(bb,cc),(cc,dd),(dd,aa)]):
                if k0 in (0,2) or (k0==1 and i%4==3) or (k0==3 and i%4==0):
                    panel(punto(*u,0),punto(*w,0),punto(*w,t),punto(*u,t),color)

        for lado in (-1,1):
            u = lado*ancho
            h = -.65
            for j in range(7 if este else 10):
                l = -.65+(arranque+.65)*(j+1)/(7 if este else 10)
                a,b = sorted((u,u+lado*(.39 if este else .33)))
                caja(a,b,h+.008,l-.008,.001,.059,PIEDRA[(2*j+lado)%5])
                ab = [(u,h),(u,l)] if lado<0 else [(u,l),(u,h)]
                panel(fondo(*ab[0]),fondo(*ab[1]),punto(*ab[1]),punto(*ab[0]),
                      [(169,146,115),(157,137,109),(177,156,126)][j%3])
                h = l
            a,b = sorted((u+lado*.38,hi if lado>0 else lo))
            pared(a,b,-.65,arranque,.002,CAL)
            a,b = sorted((u,hi if lado>0 else lo))
            pared(a,b,arranque,4.2,.002,CAL)
        # Ventana enrejada, molduras y pretil calado. Sin reproducir las dos
        # plantas residenciales genéricas que taponaban el cuerpo del portal.
        caja(-.80,.80,4.87,7.27,.005,.075,PIEDRA[2])
        caja(-.64,.64,5.04,7.12,.076,.085,(59,74,78))
        caja(-.90,.90,4.78,4.94,.008,.23,PIEDRA[1])
        for u in np.linspace(-.60,.60,9):
            caja(u-.015,u+.015,5.02,7.15,.095,.135,HIERRO)
        for h in (5.16,6.04,7.00):
            caja(-.65,.65,h,h+.035,.09,.15,HIERRO)
        caja(lo,hi,TECHO-1.04,TECHO-.85,-.15,.135,PIEDRA[2])
        caja(lo,hi,TECHO-.14,TECHO,-.17,.085,PIEDRA[1])
        for u in np.linspace(lo+.065,hi-.065,15):
            caja(u-.063,u+.063,TECHO-.85,TECHO-.14,-.12,.036,PIEDRA[3])

    frente(False)
    frente(True)
    for i,j in [(0,1),(2,3)]:
        panel((*BASE[i],Z-.65),(*BASE[j],Z-.65),(*BASE[j],Z+TECHO-.85),
              (*BASE[i],Z+TECHO-.85),CAL)
    panel(*[(*p,Z+TECHO-.85) for p in BASE],(159,132,103))
    return np.array(v,"f"),np.array(f,"i"),np.array(c,"u1")
