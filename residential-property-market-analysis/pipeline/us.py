"""Airflow stages for the two original historical US datasets."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import train as original

LAKE = Path(os.environ.get('MARKET_LAKE',ROOT/'data_lake'))
MARKETS = ('ames','king_county')


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    os.replace(temp,path)


def expected_hash(market):
    entries={line.split()[1]:line.split()[0] for line in (ROOT/'SHA256SUMS').read_text().splitlines() if line.strip()}
    return entries[f'data/{market}.csv']


def paths(market,run_key):
    runid=hashlib.sha256(run_key.encode()).hexdigest()[:20]
    return LAKE/'us'/'runs'/market/runid, LAKE/'us'/'latest'/f'{market}.json'


def execute(stage,market,run_key):
    folder,latest=paths(market,run_key);folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    statefile=folder/'state.json'
    if stage=='check':
        if statefile.exists():return
        source=ROOT/'data'/f'{market}.csv';sha=digest(source)
        if sha!=expected_hash(market):raise ValueError('Nguồn dữ liệu không khớp SHA256SUMS.')
        code={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__).resolve(),ROOT/'train.py',ROOT/'cqr.py',ROOT/'features.py']}
        prev=json.loads(latest.read_text()) if latest.exists() else {}
        state={'market':market,'run_key':run_key,'sha256':sha,'code_sha256':code,'unchanged':sha==prev.get('sha256') and code==prev.get('code_sha256'),'status':'checked'}
        save(statefile,state);return
    state=json.loads(statefile.read_text())
    if state['unchanged']:
        print(market,'dữ liệu và mã không đổi:',stage,flush=True);return
    marker=folder/f'{stage}.done'
    if marker.exists():return
    if stage=='ingest':
        source=ROOT/'data'/f'{market}.csv'
        if digest(source)!=state['sha256']:raise ValueError('Nguồn thay đổi sau bước kiểm tra.')
        dest=LAKE/'us'/'bronze'/market/f"{state['sha256']}.csv";dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if not dest.exists():
            fd,name=tempfile.mkstemp(dir=dest.parent,prefix='.copy-');os.close(fd);tmp=Path(name)
            try:
                shutil.copyfile(source,tmp)
                if digest(tmp)!=state['sha256']:raise ValueError('Bản sao không khớp checksum.')
                os.chmod(tmp,0o600);os.replace(tmp,dest)
            finally:tmp.unlink(missing_ok=True)
        elif digest(dest)!=state['sha256']:raise ValueError('Bronze không khớp checksum.')
        state['bronze']=str(dest)
    elif stage=='process':
        # Reuse the project’s original loader against the verified bronze snapshot.
        if digest(Path(state['bronze']))!=state['sha256']:raise ValueError('Bronze không khớp checksum.')
        tmp_root=Path(tempfile.mkdtemp(dir=folder));(tmp_root/'data').mkdir()
        try:
            os.symlink(Path(state['bronze']).resolve(),tmp_root/'data'/f'{market}.csv')
            prev=original.ROOT;original.ROOT=tmp_root
            try:x,y,groups=original.load_data(market)
            finally:original.ROOT=prev
        finally:shutil.rmtree(tmp_root)
        frame=x.copy();frame['target']=y.to_numpy();frame['group_id']=groups
        path=folder/'silver.parquet';tmp=folder/'silver.tmp.parquet';frame.to_parquet(tmp,index=False);os.chmod(tmp,0o600);os.replace(tmp,path)
        state.update(rows=len(frame),silver_sha256=digest(path))
    elif stage=='quality':
        silver=folder/'silver.parquet'
        if digest(silver)!=state['silver_sha256']:raise ValueError('Silver không khớp checksum.')
        frame=pd.read_parquet(silver)
        if len(frame)<100 or not np.isfinite(frame.target).all() or np.isinf(frame[original.FEATURES[:-1]].to_numpy(dtype=float)).any() or (frame.target<=0).any() or frame.group_id.isna().any():raise ValueError('Không đạt kiểm tra chất lượng.')
        fit,cal,test=original.split_groups(frame[original.FEATURES],frame.target,frame.group_id.to_numpy())
        if min(len(fit),len(cal),len(test))==0:raise ValueError('Không đủ dữ liệu để chia tập.')
        state['quality']={'rows':len(frame),'fit_rows':len(fit),'calibration_rows':len(cal),'test_rows':len(test)}
    elif stage=='train':
        if digest(folder/'silver.parquet')!=state['silver_sha256']:
            raise ValueError('Silver thay đổi sau bước kiểm tra chất lượng.')
        frame=pd.read_parquet(folder/'silver.parquet')
        out=folder/'gold';out.mkdir(mode=0o700,exist_ok=True)
        prev_out,prev_loader=original.OUT,original.load_data
        original.OUT=out
        original.load_data=lambda name: (frame[original.FEATURES].copy(),frame.target.copy(),frame.group_id.to_numpy()) if name==market else (_ for _ in ()).throw(ValueError('Unknown market'))
        try:
            original.run(market)
            from cqr import run_cqr
            run_cqr(market, loader=original.load_data, output=out)
        finally:original.OUT,original.load_data=prev_out,prev_loader
        metrics=json.loads((out/f'{market}_metrics.json').read_text())
        if not all(np.isfinite(metrics[k]) for k in ['mae','rmse','r2']):raise ValueError('Chỉ số mô hình không hợp lệ.')
        state['metrics']={k:metrics[k] for k in ['mae','rmse','r2','model','rows','fit_rows','calibration_rows','test_rows']}
        state['outputs']={p.name:digest(p) for p in out.iterdir()}
    elif stage=='warehouse':
        warehouse=LAKE/'us'/'warehouse';warehouse.mkdir(parents=True,exist_ok=True,mode=0o700)
        with (warehouse/'.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            db=duckdb.connect(str(warehouse/'markets.duckdb'))
            try:
                db.execute('BEGIN')
                db.execute('CREATE TABLE IF NOT EXISTS runs (market VARCHAR, run_key VARCHAR, rows BIGINT, mae DOUBLE, rmse DOUBLE, r2 DOUBLE, model VARCHAR, sha256 VARCHAR, PRIMARY KEY(market,run_key))')
                db.execute('CREATE TABLE IF NOT EXISTS yearly_summary (market VARCHAR, run_key VARCHAR, year INTEGER, samples BIGINT, median_price DOUBLE, PRIMARY KEY(market,run_key,year))')
                m=state['metrics'];db.execute('INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?,?,?,?)',[market,run_key,state['rows'],m['mae'],m['rmse'],m['r2'],m['model'],state['sha256']])
                db.execute('INSERT OR REPLACE INTO yearly_summary SELECT ?,?,cast(sale_year as integer), count(*), median(target) FROM read_parquet(?) GROUP BY 3',[market,run_key,str(folder/'silver.parquet')])
                db.execute('COMMIT')
            except Exception:
                db.execute('ROLLBACK');raise
            finally:db.close()
        state.update(status='succeeded',finished_at=datetime.now(timezone.utc).isoformat())
        save(statefile,state)
        save(latest,{'run_key':run_key,'sha256':state['sha256'],'code_sha256':state['code_sha256'],'run_dir':str(folder)})
    else:raise ValueError('Unknown stage')
    state['stage']=stage;save(statefile,state);marker.touch(mode=0o600)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['check','ingest','process','quality','train','warehouse']);parser.add_argument('market',choices=MARKETS);parser.add_argument('--run-key',default=os.environ.get('MARKET_RUN_KEY'))
    args=parser.parse_args();os.umask(0o077)
    if not args.run_key:parser.error('MARKET_RUN_KEY or --run-key is required')
    execute(args.stage,args.market,args.run_key)
    print(args.market,args.stage,'OK',flush=True)

if __name__=='__main__':main()
