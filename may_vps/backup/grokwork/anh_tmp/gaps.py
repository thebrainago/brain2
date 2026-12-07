import struct, os, datetime as dt
def gaps(path, since_h=48, thr=300):
    sz=os.path.getsize(path); n=(sz-56)//40
    base=dt.datetime(1899,12,30)
    # read last 600k records max
    start=max(0,n-700000)
    with open(path,'rb') as f:
        f.seek(56+start*40); data=f.read((n-start)*40)
    ts=[struct.unpack_from('<q',data,i*40)[0] for i in range(n-start)]
    ts=[base+dt.timedelta(microseconds=t) for t in ts]
    print(os.path.basename(path), 'records', n, 'last', ts[-1])
    cut=ts[-1]-dt.timedelta(hours=since_h)
    prev=None
    for t in ts:
        if t<cut: prev=t; continue
        if prev and (t-prev).total_seconds()>thr: print('  gap', prev, '->', t, round((t-prev).total_seconds()/3600,2),'h  (UTC raw)')
        prev=t
for p in (r'C:\GrokWork\feeds\GCG7.COMEX.scid', r'C:\GrokWork\feeds\ESZ6.CME.scid'): gaps(p)
print('UTC now', dt.datetime.utcnow(), 'local', dt.datetime.now())
