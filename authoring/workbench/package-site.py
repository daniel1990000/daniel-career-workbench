"""Package exact committed static assets; verify Git blobs and both size limits."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile

LIMIT = 256 * 1024 * 1024

def package(root, commit, output):
    root = Path(root).resolve(); output = Path(output).resolve()
    if output.is_relative_to(root):
        raise ValueError('Write the deployment archive outside the source checkout.')
    git = lambda *args: subprocess.check_output(['git', *args], cwd=root)
    commit = git('rev-parse', '--verify', commit + '^{commit}').decode().strip()
    hosting = json.loads(git('show', commit + ':.openai/hosting.json'))
    if hosting.get('static', {}).get('directory') != 'dist' or hosting.get('project_id') != 'appgprj_6aa4df2a84fc819195baef27de76738c':
        raise ValueError('Existing static Career Site identity is required.')
    expected = {}
    for entry in git('ls-tree', '-r', '-z', commit, '--', 'dist', '.openai/hosting.json').split(b'\0'):
        if not entry: continue
        meta, name = entry.split(b'\t', 1); mode, kind, blob = meta.split()
        if kind != b'blob' or mode not in (b'100644', b'100755'):
            raise ValueError('Only regular committed static files are permitted.')
        expected[name.decode()] = blob.decode()
    if 'dist/index.html' not in expected:
        raise ValueError('Missing committed static index.')
    output.parent.mkdir(parents=True, exist_ok=True)
    tmp = output.with_suffix(output.suffix + '.tmp')
    archive = subprocess.Popen(['git', 'archive', '--format=tar', commit, 'dist', '.openai/hosting.json'], cwd=root, stdout=subprocess.PIPE)
    seen = set(); expanded = 0; file_bytes = 0
    class Counted:
        def __init__(self, target): self.target = target; self.count = 0
        def write(self, data):
            self.count += len(data)
            if self.count > LIMIT: raise ValueError('Expanded deployment tar exceeds 256 MiB; preserve historical downloads and reduce new runtime output.')
            return self.target.write(data)
    try:
        with tmp.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0, compresslevel=6) as zipped:
            counted = Counted(zipped)
            with tarfile.open(fileobj=archive.stdout, mode='r|') as source, tarfile.open(fileobj=counted, mode='w|', format=tarfile.USTAR_FORMAT) as target:
                for member in source:
                    if member.isdir():
                        member.pax_headers = {}; target.addfile(member); continue
                    if not member.isfile() or member.name not in expected: raise ValueError('Unexpected archive entry: ' + member.name)
                    content = source.extractfile(member).read()
                    blob = hashlib.sha1(b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest()
                    if blob != expected[member.name]: raise ValueError('Archive/Git blob mismatch: ' + member.name)
                    seen.add(member.name); file_bytes += len(content); member.pax_headers = {}
                    target.addfile(member, io.BytesIO(content))
            expanded = counted.count
        if archive.wait() != 0: raise ValueError('git archive failed.')
        if seen != set(expected): raise ValueError('Archive omitted committed static files.')
        if tmp.stat().st_size > LIMIT: raise ValueError('Compressed archive exceeds 256 MiB.')
        tmp.replace(output)
    finally:
        if archive.poll() is None: archive.kill(); archive.wait()
        if tmp.exists(): tmp.unlink()
    digest = hashlib.sha256()
    with output.open('rb') as source:
        while chunk := source.read(1024 * 1024): digest.update(chunk)
    return dict(commit=commit, archive=str(output), sha256=digest.hexdigest(), files=len(seen), fileBytes=file_bytes, expandedTarBytes=expanded, compressedBytes=output.stat().st_size, limitBytes=LIMIT, expandedHeadroomBytes=LIMIT-expanded, allGitBlobsVerified=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit', default='HEAD'); parser.add_argument('--out', required=True); parser.add_argument('--receipt')
    args = parser.parse_args()
    result = package(Path(__file__).resolve().parents[2], args.commit, args.out)
    text = json.dumps(result, indent=2) + '\n'
    if args.receipt: Path(args.receipt).write_text(text)
    print(text)
