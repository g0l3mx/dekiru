# -*- coding: utf-8 -*-
"""Alkarisi'nin beden bicimi: MakeHuman hedefleri + elle bicimlendirme"""
from insan import *
H=makro('female',{'old':0.55,'young':0.45},'minmuscle','minweight',('maxheight',0.9),('uncommonproportions',0.35))
H.update({'head-scale-vert-incr':0.55,'head-oval':0.4,'head-age-incr':0.35,'head-fat-decr':1.0,'chin-height-incr':0.45,'chin-width-decr':0.55,'chin-bones-decr':0.4,'chin-jaw-drop-incr':0.35,'lr:cheek-volume-decr':1.25,'lr:cheek-inner-decr':1.2,'lr:cheek-bones-incr':0.75,'nose-scale-horiz-decr':0.6,'nose-width2-decr':0.7,'nose-volume-decr':0.8,'nose-point-width-decr':0.6,'nose-hump-incr':0.35,
 'lr:eye-scale-incr':0.55,'lr:eye-push2-in':0.5,'lr:eye-bag-in':0.7,'lr:eye-corner2-down':0.4,'forehead-temple-decr':1.0,'neck-scale-vert-incr':0.75,'neck-scale-horiz-decr':0.7,'neck-scale-depth-decr':0.6,'mouth-scale-horiz-incr':0.55,'mouth-lowerlip-volume-decr':0.8,'mouth-upperlip-volume-decr':0.8,'mouth-angles-down':0.5,
 'lr:hand-fingers-length-incr':1.35,'lr:hand-fingers-diameter-decr':0.9,'lr:hand-fingers-distance-incr':0.3,'lr:lowerarm-scale-vert-incr':0.8,'lr:upperarm-scale-vert-incr':0.5,'lr:lowerarm-fat-decr':1.0,'lr:upperarm-fat-decr':1.0,'lr:lowerarm-scale-horiz-decr':0.35,'torso-scale-depth-decr':0.35,'torso-scale-horiz-decr':0.3,'lr:upperleg-fat-decr':0.8,'lr:lowerleg-fat-decr':0.8})
IFADE=[p.split('/')[-1][:-7] for p in glob.glob(MH+'/targets/expression/units/caucasian/*.target')]
def bicim(ek=None):
    h=dict(H); [h.__setitem__(k,h.get(k,0)+v) for k,v in (ek or {}).items()]; return insan(h)
