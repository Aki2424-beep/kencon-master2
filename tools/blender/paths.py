import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import infra,layout; import numpy as np
r=lambda D:[[round(float(v),2) for v in p] for p in D]
L=json.load(open(sys.argv[1])); L['paths']=dict(bridge=r(infra.bridge_path()),express=r(infra.exp_path())); json.dump(L,open(sys.argv[1],'w'),separators=(',',':')); print('paths ok')
