import cv2,sys,os
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Maps/'+os.environ.get('YM_MAP','yeouido')+'/'
a,b=sys.argv[1:]
for n in('z02','tile'):
    d=cv2.absdiff(cv2.imread(G+f'Gen/reg_{a}_{n}.png'),cv2.imread(G+f'Gen/reg_{b}_{n}.png'));print(n,'max',d.max(),'pixels',(d.max(2)>0).sum())
