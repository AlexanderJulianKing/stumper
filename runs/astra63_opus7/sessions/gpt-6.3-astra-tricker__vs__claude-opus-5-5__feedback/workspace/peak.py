import math
p=1000000007
r=pow((p+1)//2,(p+1)//4,p)
a=sum(1/(1+(n/p)**2+2.**(n-60)*(1+math.cos(math.pi*(2*n*n-1)/p))) for n in range(1,241))
b=math.pi*math.sinh(2*math.pi)/(math.cosh(2*math.pi)-math.cos(2*math.pi*r/p))
print(r,(2*r*r-1)%p,a,b,a+b,10*(a+b))
