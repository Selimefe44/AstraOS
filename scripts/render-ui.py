"""Render AstraOS's original full-colour application icons and Ask artwork."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageColor
ROOT = Path(__file__).resolve().parents[1] / "overlay/usr/local/share/astra/ui"
ROOT.mkdir(exist_ok=True)
S = 4
N = 100*S
def scale(points):
    return tuple(round(n*S) for n in points)

def icon(name,top,bottom):
    a,b = [np.array(ImageColor.getrgb(c)) for c in (top,bottom)]
    y,x = np.ogrid[:N,:N]
    t = ((.75*y+.25*x)/N)[...,None]
    im=Image.fromarray((a+(b-a)*t).astype('uint8')).convert('RGBA')
    d=ImageDraw.Draw(im)
    def rect(xy,r,c): d.rounded_rectangle(scale(xy),radius=r*S,fill=c)
    def stroke(xy,c='white',w=6): d.line(scale(xy),fill=c,width=w*S,joint='curve')
    def poly(xy,c): d.polygon(scale(xy),fill=c)
    if name=='astra':
        poly([14,76,46,16,55,16,40,59,29,76],'white')
        poly([52,38,83,76,61,76,46,54],'#ffac62')
        poly([45,62,52,69,43,79,36,72],'#ffe5b3')
    elif name=='files':
        rect([11,23,46,56],6,'#bbebff')
        rect([11,29,89,76],7,'#bbebff')
        rect([17,33,83,63],4,'#1883da')
        rect([19,37,81,60],4,'white')
        rect([10,42,90,78],7,'#75d7ff')
        stroke([16,43,84,43],'#d8fbff',2)
    elif name=='notes':
        rect([0,27,100,100],0,'#fafafa')
        for i in [42,57,72,87]: stroke([12,i,88,i],'#c2c7d2',2)
        stroke([0,26,100,26],'#e29b1b',2)
        stroke([0,28,100,28],'#fff4d6',2)
    elif name=='data':
        for x,h in [(17,24),(41,45),(65,62)]:rect([x,79-h,x+17,79],4,'white')
    elif name=='editor':
        stroke([34,32,15,50,34,68],'white',7)
        stroke([66,32,85,50,66,68],'white',7)
        stroke([57,21,43,79],'#dcf2ff',6)
    elif name=='terminal':
        rect([6,6,94,94],18,'#172033')
        stroke([21,32,42,50,21,68],'white',7)
        stroke([50,68,78,68],'#79f7ce',6)
    mask=Image.new('L',im.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,N-1,N-1),radius=S*24,fill=255)
    im.putalpha(mask)
    im.resize((128,128),Image.Resampling.LANCZOS).save(ROOT/(name+'.png'))

def orb():
    y,x=np.mgrid[-1.24:1.24:512j,-1.24:1.24:512j]
    r=np.hypot(x,y)
    z=np.sqrt(np.maximum(0,1-r*r))
    u=.65*x+.5*y-.43*z
    v=.75*y-.55*x+.42*z
    def mix(base,color,amount):
        return base+(np.array(color)-base)*np.clip(amount,0,1)[...,None]
    rgb=mix(np.array([38,93,250]),[162,83,246],.6+.7*v)
    for center,width,color in [(-.63,.47,[80,222,255]),(.34,.46,[247,141,226]),(.53,.26,[255,190,139]),(.82,.37,[255,239,218])]:
        rgb=mix(rgb,color,np.exp(-((u+.14*np.sin(v*5)-center)/width)**2))
    for a,b in [(.37,.15),(-.52,.19),(-.58,.02)]:
        k=u+a+.24*np.sin(v*3.4+.8)
        rgb=mix(rgb,[250,255,255],.67*np.exp(-abs(k)/np.where(k>0,b,.012)))
    rgb=mix(rgb,[238,250,255],.8*np.exp(-z*4))
    rgb=mix(rgb,[255,255,255],.88*np.exp(-((x+.44)**2+(y+.52)**2)/.048))
    alpha=np.where(r<1,255,45*np.exp(-((r-1)/.145)**2))
    img=Image.fromarray(np.dstack([rgb,alpha]).astype('uint8'))
    d=ImageDraw.Draw(img)
    for cx,cy,k in [(257,250,92),(333,167,31),(183,331,19)]:
        theta=np.linspace(0,np.pi*2,100)
        d.polygon(list(zip(cx+k*np.cos(theta)**3,cy+k*np.sin(theta)**3)),fill='white')
    img.resize((224,224),Image.Resampling.LANCZOS).save(ROOT/'orb.png')

if __name__=='__main__':
    for data in [('astra','#334a7a','#091739'),('files','#38c3ff','#0859dc'),
                 ('data','#6dde90','#049461'),('terminal','#687892','#28364d'),
                 ('editor','#a28aff','#5627d9'),('notes','#ffdb57','#ffa30a')]:
        icon(*data)
    orb()
