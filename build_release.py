import argparse 
import pathlib 
import shutil 
import subprocess 
from datetime import datetime 
def main(): 
    ap = argparse.ArgumentParser() 
    ap.add_argument('--tag', default='v110') 
    args = ap.parse_args() 
    root = pathlib.Path(__file__).resolve().parent 
    portable_spec = root / f'RESP2_{args.tag}_portable.spec' 
    if not portable_spec.exists(): 
        raise SystemExit(f'missing spec: {portable_spec}') 
    subprocess.run(['pyinstaller', '--noconfirm', str(portable_spec)], check=True, cwd=str(root)) 
    dist_dir = root / 'dist' / f'RESP2_{args.tag}_portable' 
    if not dist_dir.exists(): 
        raise SystemExit(f'missing dist: {dist_dir}') 
    stamp = datetime.now().strftime('%Y%m%d_%H%M') 
    release_root = root / 'releases' / f'RESP2_{args.tag}_{stamp}' 
    release_root.parent.mkdir(parents=True, exist_ok=True) 
    if release_root.exists(): 
        shutil.rmtree(release_root) 
    shutil.copytree(dist_dir, release_root) 
    archive = shutil.make_archive(str(release_root), 'zip', root_dir=str(release_root.parent), base_dir=release_root.name) 
    print('Release folder:', release_root) 
    print('Release zip:', archive) 
if __name__ == '__main__': 
    main()
