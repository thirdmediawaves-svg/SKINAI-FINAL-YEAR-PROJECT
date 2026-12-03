import cv2, numpy as np, sys
rng=np.random.default_rng(1)
def face(path, bright=1.0, blur=False, small=False, shiny=False, red=False):
    img=np.full((800,600,3),(70,90,60),np.uint8)
    img=img+rng.integers(0,40,img.shape,dtype=np.uint8)  # textured background
    center=(300,400); axes=(110,150) if small else (210,280)
    cv2.ellipse(img,center,axes,0,0,360,(125,165,215),-1)
    # texture on skin + eyes/mouth for sharp edges
    noise=rng.normal(0,9,img.shape)
    img=np.clip(img+noise,0,255).astype(np.uint8)
    s=0.5 if small else 1
    for dx in (-70,70): cv2.circle(img,(300+int(dx*s),int(400-60*s)),int(18*s),(40,40,40),-1)
    cv2.ellipse(img,(300,int(400+110*s)),(int(60*s),int(18*s)),0,0,180,(60,60,150),4)
    if shiny:
        for _ in range(60): cv2.circle(img,(int(rng.integers(220,380)),int(rng.integers(260,420))),6,(250,250,250),-1)
    if red:
        for _ in range(40): cv2.circle(img,(int(rng.integers(180,420)),int(rng.integers(330,560))),7,(70,70,200),-1)
    img=np.clip(img.astype(float)*bright,0,255).astype(np.uint8)
    if blur: img=cv2.GaussianBlur(img,(41,41),0)
    cv2.imwrite(path,img)
import os; os.makedirs('tests/faces', exist_ok=True); os.chdir('tests/faces')
face('good.jpg'); face('dark.jpg',bright=0.25); face('blurry.jpg',blur=True); face('small.jpg',small=True)
face('oily_acne.jpg',shiny=True,red=True)
open('notimage.jpg','wb').write(b'hello')
print('ok')
