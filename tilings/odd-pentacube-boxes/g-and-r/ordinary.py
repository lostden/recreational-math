from exclude import search
import sys
def cases(limit):
    for a in range(2,7):
        for b in range(a,13):
            for c in range(b,5*limit//(a*b)+1):
                if a*b*c%5==0 and a*b*c<5*limit and ((a+1)//2)*((b+1)//2)*((c+1)//2)<=a*b*c//5:
                    yield a,b,c
if __name__=='__main__':
    for tag,limit in [("G'",40),('G',54)]:
        seen=0
        for dim in sorted(cases(limit),key=lambda r:r[0]*r[1]*r[2]):
            if search(tag,dim):
                print('New',tag,dim)
                break
            seen+=1
        else:print('ALL',tag,seen,'below',limit,flush=True)
