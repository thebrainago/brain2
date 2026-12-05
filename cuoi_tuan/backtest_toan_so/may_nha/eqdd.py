import re,glob,os,csv
w=csv.writer(open(r'D:\cuoi_tuan\bts\res\eqdd.txt','w',newline='')); w.writerow(['ten','eq_dd','bal_dd','net','trades','min_margin'])
for f in glob.glob(r'D:\cuoi_tuan\bts\res\bt_*.htm'):
    t=open(f,encoding='utf-16').read(); t=re.sub(r'\s+',' ',re.sub('&nbsp;',' ',re.sub(r'<[^>]+>',' ',t)))
    g=lambda k: (re.search(re.escape(k)+r' ([-\d ]+\.\d+)',t) or [None,''])[1].replace(' ','')
    w.writerow([os.path.basename(f)[3:-4],g('Equity Drawdown Maximal:'),g('Balance Drawdown Maximal:'),g('Total Net Profit:'),(re.search(r'Total Trades: (\d+)',t) or [0,0])[1],''])
