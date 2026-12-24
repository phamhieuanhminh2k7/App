exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
F=_b.build("v0"); st=[0]+[max(0,round(F.W[p["ids"][0]]["s"]*30)-2) for p in F.phrases()["phrases"][1:]]+[F.n]
copyrun('v6','v8')                                 # undo of note 7: the rows kept before it
with safe.heavy("fresh trial t4a: stills"):
    _b.build('v8'); D,out=judge('v6','v8',[]); print("v8 against v6:",D,out)
    stills('v7','v8',[10.6,11.5],'note 8.png')
    from PIL import Image, ImageDraw
    ims=[pic('v8',round(s*30),.25) for s in (1.5,14.0,17.5,20.5)]
    S=Image.new("RGB",(ims[0].width*4+18,ims[0].height),(120,120,120))
    for i,im in enumerate(ims): S.paste(im,(i*(im.width+6),0))
    S.save(T+'stills4.png')
