# -*- coding: utf-8 -*-
"""Mum alevi dokusu (v: 0 dip, 1 uc). python alev.py"""
import os,numpy as np; from PIL import Image
U=os.path.dirname(os.path.abspath(__file__)); h,w=128,64; v=1-(np.mgrid[0:h,0:w][0]+0.5)/h
dur=[(0.0,(0.03,0.06,0.30),0.0),(0.10,(0.06,0.10,0.42),0.35),(0.24,(0.75,0.42,0.16),0.65),(0.42,(1.0,0.80,0.46),1.0),(0.68,(1.0,0.72,0.34),1.0),(0.86,(1.0,0.48,0.14),0.7),(1.0,(0.9,0.28,0.05),0.0)]
t=[d[0] for d in dur]; im=np.dstack([np.interp(v,t,[d[1][k] for d in dur]) for k in range(3)]+[np.interp(v,t,[d[2] for d in dur])]); Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(os.path.dirname(U)+'/Assets/Dokular/Alev_R.png'); print('alev')
