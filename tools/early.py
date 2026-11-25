from PIL import Image
def render(rows, pal, out, scale, outline=False):
    w=max(len(r) for r in rows); h=len(rows)
    g=[(r+"."*w)[:w] for r in rows]
    img=Image.new("RGBA",(w+2,h+2),(0,0,0,0))
    filled=set()
    for y,r in enumerate(g):
        for x,c in enumerate(r):
            if c!="." and c in pal:
                img.putpixel((x+1,y+1),tuple(int(pal[c][i:i+2],16) for i in (1,3,5))+(255,)); filled.add((x+1,y+1))
    if outline:
        for y in range(h+2):
            for x in range(w+2):
                if (x,y) not in filled and any((x+a,y+b) in filled for a,b in((1,0),(-1,0),(0,1),(0,-1))):
                    img.putpixel((x,y),(20,15,28,255))
    img.resize(((w+2)*scale,(h+2)*scale),Image.NEAREST).save(out)
v1=["......KKKKK.......","....KKHHHHHKK...K.","...KHHHHHHHHHK.KwK","..KHHHHHHHHHHHKKWK","..KHhKKKKKKKhHKKWK","..KHKFFFFFFFKHKKwK","..KHKFEFFFEFKHKKWK","..KHKFFFFFFFKHKKWK","..KRRRRRRRRRRhKKwK",".KRRrRRRRRRrRhKKWK","KRrKTTTTTTTTTK.KwK",".KRKtTTTTTTTtK.KWK","..KKTTTTTTTTTKGGGG","...KBBBBYBBBBKSNSK","...KTTTTTTTTTK.KNK","...KTTTTKTTTTK..G.","...KPPPPKKPPPPK...","...KPPPK..KPPPK...","..KOOOOK..KOOOOK..","..KKKKKK..KKKKKK.."]
p1={"K":"#1a1423","H":"#3b3f6b","h":"#2a2c4f","F":"#1f1b2e","E":"#7ff5ff","R":"#e5552d","r":"#a83a1f","T":"#6b4a3a","t":"#523628","B":"#2b1d18","Y":"#f2c14e","P":"#3a3550","O":"#5a3a26","W":"#bff7ff","w":"#5fd3e6","G":"#c9a24a","S":"#e8b98f","N":"#4a2f22"}
render(v1,p1,"01_first_try_hooded_wanderer.png",16)
L=["....................","....................","...............12222",".............1112222","...........111222222","..........1122222222",".........11222222222","........112222222222","........122222333333",".......1222223FFFFFF",".......122223FeeFFFF",".......12223FFEEFFFF",".......12223FFEEFFFF",".......12223FFFFFFFF","........1223FFFFFFFF","........12aaaaaaaaaa",".......12aRRRRRRRRRR",".......1aRRRRRRRRRRR","........rRRRRRRRRrrr","......mmMrrRRRRRRRrr",".....mmmMMnrrrrrrrrr",".....mMMMMnLLmmmmmmm",".....nMMMnnTLmMMMMMM","......nnn.TTLmMMMMMM","......LLT.TTLnMMMMMM","......LTt.TTTnnMMMMM","......SSs.tTTTnnnnnn","......Sss.BBBBBBBBBY",".......ss.tLTTTTTTTT","..........tLLTTTTTTT","..........ttLTTTTTtt","..........tttttttt..","...........PPPPPP...","...........PPPPPp...","...........pPPPPp...","..........oOOOOOo...",".........oOOOOOOo...",".........ooooooooo.."]
dk={"1":"2","2":"3","3":"4","a":"R","R":"r","r":"q","m":"M","M":"n","n":"N","L":"T","T":"t","t":"u","P":"p","p":"Q","O":"o","o":"U","S":"s","s":"V","Y":"y"}
p2={"1":"#6a70b0","2":"#454a84","3":"#2c2f58","4":"#1c1d3a","F":"#0e0b16","E":"#c8fdff","e":"#3fb6d6","a":"#ff9a5a","R":"#e5552d","r":"#a83a1f","q":"#6e2414","m":"#e3e7f0","M":"#9aa3b8","n":"#5e667d","N":"#3c4256","L":"#9a6a48","T":"#6b4a3a","t":"#4a3026","u":"#331f19","B":"#2b1d18","Y":"#f2c14e","y":"#b8862b","P":"#4a4566","p":"#2f2b45","Q":"#211e33","O":"#8a5a36","o":"#55361f","U":"#352114","S":"#6a4632","s":"#3f2819","V":"#2a1a10"}
rows=[]
for r in L:
    r=(r+"."*20)[:20]; full=list(r)+["."]*20
    for x,c in enumerate(r):
        if c!=".": full[39-x]=dk.get(c,c)
    rows.append("".join(full))
render(rows,p2,"02_second_try_shaded_wanderer.png",10,outline=True)
