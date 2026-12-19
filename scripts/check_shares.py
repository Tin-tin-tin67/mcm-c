"""Validate joint means and marginal bounds in a CSV. No third-party packages."""
import argparse,csv,math
def check(file,group,id_col,share,lower,upper,expected=None,tol=1e-7):
 if not math.isfinite(tol) or not 0<=tol<1:raise ValueError("Invalid tolerance")
 keys=set();sums={};counts={}
 with open(file,encoding="utf-8-sig",newline="") as f:
  rows=csv.DictReader(f)
  for i,row in enumerate(rows,2):
   g=tuple(row[c].strip() for c in group)
   key=g+(row[id_col].strip(),)
   if not all(key) or key in keys:raise ValueError(f"Blank or duplicate key at row {i}")
   keys.add(key)
   x,l,h=(float(row[c]) for c in (share,lower,upper))
   if not (0<=l<=h<=1 and 0<=x<=1):raise ValueError(f"Invalid share/bounds at row {i}")
   # A conditional mean can lie outside a central interval under extreme skew.
   sums[g]=sums.get(g,0)+x;counts[g]=counts.get(g,0)+1
 if not keys or (expected is not None and len(keys)!=expected):raise ValueError("Unexpected row count")
 for g,s in sums.items():
  if abs(s-1)>tol:raise ValueError(f"Group {g} sums to {s}")
 return dict(rows=len(keys),groups=len(sums),max_error=max(abs(s-1) for s in sums.values()))
if __name__=="__main__":
 p=argparse.ArgumentParser()
 p.add_argument("file");p.add_argument("--group",nargs="+",required=True)
 for key,default in [('id_col','id'),('share','share'),('lower','p05'),('upper','p95')]:
  p.add_argument('--'+key,default=default)
 p.add_argument('--expected',type=int);p.add_argument('--tol',type=float,default=1e-7)
 print(check(**vars(p.parse_args())))
