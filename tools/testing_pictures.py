"""The pictures of Azaman's testing shops: a drawing on its own calm ground, as WebP.

Put the drawings named in P in <dir>/raw, then: python tools/testing_pictures.py <dir>
The results are served by the website, public/images/testing (AZM-techwebsite)."""
import sys,os
from PIL import Image,ImageFilter,ImageDraw
R=sys.argv[1]
# name: (file, W,H, ground top, ground bottom, scale)
P={
 'jollof':('dish_rice',900,1160,'#F7D9A6','#EFC27E',.92),
 'grilled-chicken':('dish_grill',900,900,'#CFE3D2','#A9CBB0',.95),
 'light-soup':('dish_soup',900,700,'#DDE6F2','#B9CBE2',.8),
 'burger':('dish_burger',900,1000,'#F4C9BC','#E9A894',.95),
 'pizza':('dish_pizza',900,820,'#D9EBE6','#AFD3CA',.92),
 'sobolo':('dish_drink',900,1200,'#F6D3DC','#E9AEBE',.95),
 'ice-cream':('dish_dessert',900,1120,'#D6E4F5','#AEC8E8',.95),
 'garden-salad':('dish_bowl',900,760,'#F6E5B8','#EBCF86',.85),
 't-shirt':('goods_tshirt',900,1080,'#F6E3C4','#EBC993',.98),
 'notebook':('goods_notebook',900,1160,'#F4CFC4','#E8AC9B',.95),
 'water-bottle':('goods_bottle',900,1200,'#F8E2B4','#F0C877',1.0),
 'headphones':('goods_headphones',900,860,'#D3E5DF','#A8CDC2',.92),
 'mug':('goods_mug',900,780,'#F7E7C6','#EDCF98',.86),
 'lamp':('goods_lamp',900,1200,'#C9D8EC','#9FB9DA',1.0),
 'tote-bag':('goods_tote',900,1040,'#CFE3D2','#A3C8AB',.95),
 'room-single':('room_single_04',1200,900,'#E6EEF2','#C6D8DF',1.12),
 'room-double':('room_double_03',1200,900,'#F3E7CF','#E3CC9E',1.12),
 'room-suite':('room_suite_05',1200,900,'#DCE9E3','#B3D0C4',1.12),
 'cover-eat':('dining_room',1400,900,'#F7E3CC','#EDC39C',1.1),
 'cover-shop':('store',1400,900,'#E7E0F6','#C6B8E8',1.1),
 'cover-stay':('facade',1400,900,'#CFE6F3','#A9CFE5',1.1),
 'candle':('goods_candle',900,820,'#D9D3EE','#B7ABDD',.88),
}
h=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))
for n,(f,W,H,a,b,s) in P.items():
    a,b=h(a),h(b); g=Image.new('RGB',(1,H))
    for y in range(H): g.putpixel((0,y),tuple(round(a[i]+(b[i]-a[i])*y/H) for i in range(3)))
    g=g.resize((W,H)).convert('RGBA')
    o=Image.open(f'{R}/raw/{f}.png').convert('RGBA'); o=o.crop(o.getbbox())
    k=min(W*.78/o.width,H*.72/o.height)*s/.95; o=o.resize((round(o.width*k),round(o.height*k)),Image.LANCZOS)
    x,y=(W-o.width)//2,round((H-o.height)*.52)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sh); cy=y+o.height-o.width*.05
    d.ellipse((x+o.width*.08,cy-o.width*.07,x+o.width*.92,cy+o.width*.09),fill=(60,40,25,70)); sh=sh.filter(ImageFilter.GaussianBlur(26))
    g=Image.alpha_composite(g,sh); g.alpha_composite(o,(x,y)); g.convert('RGB').save(f'{R}/{n}.webp',quality=84,method=6)
    print(n,W,H,os.path.getsize(f'{R}/{n}.webp'))
W=Image.new('RGB',(8*200,3*280),'white')
for i,n in enumerate(P):
    im=Image.open(f'{R}/{n}.webp'); im.thumbnail((190,270)); W.paste(im,((i%8)*200+5,(i//8)*280+5))
W.save(f'{R}/sheet.png')
