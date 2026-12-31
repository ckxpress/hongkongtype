# list characters whose outline changed between two builds
import pickle,sys
a,b=[pickle.load(open(p,'rb'))[0] for p in sys.argv[1:3]];d=[c for c in b if a.get(c)!=b[c]];print(len(d));open('diff.txt','w').write(''.join(d))
