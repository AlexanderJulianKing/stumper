from itertools import combinations
def stats(n):
 a=b=diff=0
 for s in combinations(range(12),n):
  c=[sorted((x-y)%12 for x in s) for y in s]
  f=min(c,key=lambda l:(l[-1],l))
  r=min(c,key=lambda l:l[::-1])
  if list(s)==f:
   a+=sum(f)
   b+=sum(r)
   diff+=f!=r
 return a,b,diff
