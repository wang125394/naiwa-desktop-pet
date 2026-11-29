from PIL import Image
import numpy as np, os
d = "src/ready"
names = ["0_original.png","laugh.png","point.png","mouth.png","chew.png","full.png","walk1.png","walk2.png"]
frames = [Image.open(os.path.join(d,n)).convert("RGBA") for n in names]
w,h = frames[0].size
for bgc, tag in (((22,22,26),"dark"), ((250,250,250),"light")):
    sheet = Image.new("RGB",(w*4,h*2),bgc)
    for i,f in enumerate(frames):
        b = Image.new("RGB", f.size, bgc); b.paste(f,(0,0),f)
        sheet.paste(b, ((i%4)*w,(i//4)*h))
    sheet.resize((w*2,h)).save("build/sheet_%s.png"%tag)
print("ok")
