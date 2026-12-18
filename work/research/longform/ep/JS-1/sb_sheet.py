import json,sys,os
from PIL import Image,ImageDraw
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw','sb')
for vid in sys.argv[1:]:
    m=json.load(open(f'{D}/{vid}.json',encoding='utf-8'));f=m['fmt'];R,C=f['rows'],f['columns']
    tiles=[]
    for fr in m['frags']:
        im=Image.open(f'{D}/{vid}_{fr["i"]:02d}.jpg');w,h=im.size;tw,th=w//C,h//R;n=R*C;d=(fr['dur'] or 0)/n
        for k in range(n): tiles.append((fr['start']+k*d,im.crop(((k%C)*tw,(k//C)*th,(k%C+1)*tw,(k//C+1)*th))))
    pick=[tiles[int(i*len(tiles)/36)] for i in range(36)]
    W,H=240,135;S=Image.new('RGB',(W*6,H*6))
    for i,(t,im) in enumerate(pick):
        x,y=(i%6)*W,(i//6)*H;S.paste(im.resize((W,H)),(x,y));dr=ImageDraw.Draw(S);dr.rectangle((x,y,x+44,y+14),fill='black');dr.text((x+2,y+1),str(int(t)),fill='yellow')
    S.save(f'{D}/{vid}_sheet.jpg',quality=85);print(vid,len(tiles))
