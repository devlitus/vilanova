import json,numpy as np
from PIL import Image,ImageDraw
a=Image.new('L',(2001,2001))
d=ImageDraw.Draw(a)
for line in json.load(open('walls.json')):
 d.line([round(1000+x*4) for x in line],255,3)
d.rectangle((0,0,2000,2000),outline=255,width=9)
ImageDraw.floodfill(a,(968,1044),100)
g=np.array(a)==100
for x,y in [(-8,11),(12,71),(81,88),(-192,211),(-35,235),(80,-130)]:
 j,i=np.where(g)
 k=np.argmin((i-1000-4*x)**2+(j-1000-4*y)**2)
 print((i[k]-1000)/4,(j[k]-1000)/4)
open('walk.bin','wb').write(g.tobytes())
a.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((500,500)).save('map.png')
