"""Ausschnitt mehrfach mitlesen (normal, langsamer, höher): python3 horch.py Datei von bis"""
import sys
from mit import *
f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); x=lies(f)[int(a*SR):int(b*SR)]
V=[x, ff(x,'atempo=0.85'), ff(x,'atempo=0.7'), ff(x,'asetrate=46500,aresample=44100'), ff(x,'highpass=f=200,lowpass=f=6000,atempo=0.9')]
for w in woerter_viele([np.concatenate([still(0.4),v,still(0.4)]) for v in V]): print(' '.join(q[0] for q in w))
