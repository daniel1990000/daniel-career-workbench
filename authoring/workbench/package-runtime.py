"""Package a built Worker bound to exact committed static source and manifests."""
import argparse,gzip,hashlib,io,json,subprocess,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];LIMIT=256*1024*1024

def package(commit,output):
 git=lambda *args:subprocess.check_output(['git',*args],cwd=ROOT)
 commit=git('rev-parse',commit).decode().strip();manifest=json.loads(git('show',commit+':runtime/generated/assets.json'));hosting=json.loads(git('show',commit+':.openai/hosting.json'))
 if hosting!={'project_id':'appgprj_6aa4df2a84fc819195baef27de76738c','d1':'DB','r2':'BUCKET','capabilities':['mcp']}:raise ValueError('Unexpected Career Worker identity/bindings')
 if manifest['mode']=='thin':
  receipt=json.loads(git('show',commit+':ops/stages-3-4-20261019/R2-VERIFICATION.json'));keys=sorted(o['sha256'] for o in manifest['objects'])
  if not receipt.get('passed') or receipt.get('siteProjectId')!=hosting['project_id'] or receipt.get('verifiedKeys')!=keys or receipt.get('manifestObjectSetSHA256')!=hashlib.sha256('\n'.join(keys).encode()).hexdigest():raise ValueError('Thin delivery requires complete matching R2 verification')
 source=subprocess.Popen(['git','archive','--format=tar',commit,'dist'],cwd=ROOT,stdout=subprocess.PIPE);seen=set()
 with tarfile.open(fileobj=source.stdout,mode='r|') as archive:
  for item in archive:
   if not item.isfile():continue
   key='/'+item.name.removeprefix('dist/');content=archive.extractfile(item).read();entry=manifest['entries'].get(key)
   if not entry or hashlib.sha256(content).hexdigest()!=entry['sha256']:raise ValueError('Committed source/asset mismatch: '+item.name)
   seen.add(key)
 if source.wait()!=0 or seen!=set(manifest['entries']):raise ValueError('Static source inventory differs')
 for key,entry in manifest['entries'].items():
  if manifest['mode']=='thin' and entry['offload']:continue
  data=(ROOT/'runtime/dist/client'/entry['staticPath'].lstrip('/')).read_bytes()
  if entry['gzip']:data=gzip.decompress(data)
  if hashlib.sha256(data).hexdigest()!=entry['sha256']:raise ValueError('Built static bytes differ: '+key)
 output=Path(output).resolve()
 if output.is_relative_to(ROOT):raise ValueError('Write archive outside source checkout')
 files=[(ROOT/'runtime/.openai/hosting.json','.openai/hosting.json')]
 for folder,prefix in [('server','dist/server'),('client','dist/client'),('.openai','dist/.openai')]:
  for file in sorted((ROOT/'runtime/dist'/folder).rglob('*')):
   if file.is_file():files.append((file,prefix+'/'+file.relative_to(ROOT/'runtime/dist'/folder).as_posix()))
 if json.loads((ROOT/'runtime/dist/.openai/hosting.json').read_text())!=hosting:raise ValueError('Built hosting manifest differs')
 for file in (ROOT/'runtime/drizzle').rglob('*'):
  if file.is_file() and file.read_bytes()!=(ROOT/'runtime/dist/.openai/drizzle'/file.relative_to(ROOT/'runtime/drizzle')).read_bytes():raise ValueError('Built migration differs from committed source')
 if not any(name=='dist/.openai/drizzle/meta/_journal.json' for _,name in files):raise ValueError('Hosted migration metadata is absent')
 output.parent.mkdir(parents=True,exist_ok=True);tmp=output.with_suffix('.tmp');expanded=0
 class Counted:
  def __init__(self,target):self.target=target;self.count=0
  def write(self,data):
   self.count+=len(data)
   if self.count>LIMIT:raise ValueError('Expanded Worker archive exceeds256MiB')
   return self.target.write(data)
 with tmp.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as compressed:
  counter=Counted(compressed)
  with tarfile.open(fileobj=counter,mode='w|',format=tarfile.PAX_FORMAT) as archive:
   for file,name in files:
    data=file.read_bytes();info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644;info.mtime=0;archive.addfile(info,io.BytesIO(data))
  expanded=counter.count
 if tmp.stat().st_size>LIMIT:raise ValueError('Compressed Worker archive exceeds256MiB')
 tmp.replace(output);return {'commit':commit,'archive':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'files':len(files),'expandedTarBytes':expanded,'compressedBytes':output.stat().st_size,'limitBytes':LIMIT,'expandedHeadroomBytes':LIMIT-expanded,'allGitBlobsVerified':True,'staticSourceFilesVerified':len(seen),'mode':manifest['mode'],'objects':manifest['stats']['uniqueObjects']}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--commit',default='HEAD');p.add_argument('--out',required=True);a=p.parse_args();print(json.dumps(package(a.commit,a.out),indent=2))
