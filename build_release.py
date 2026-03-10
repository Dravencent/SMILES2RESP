import argparse 
import pathlib 
import shutil 
import subprocess 
from datetime import datetime 
 
def main(): 
    parser = argparse.ArgumentParser() 
    parser.add_argument('--tag', default='v120') 
    args = parser.parse_args() 
    root = pathlib.Path(__file__).resolve().parent 
    spec_path = root / f'RESP2_{args.tag}_portable.spec' 
    if not spec_path.exists(): 
        raise SystemExit(f'missing spec: {spec_path}') 
    subprocess.run(['pyinstaller', '--noconfirm', str(spec_path)], check=True, cwd=str(root)) 
    dist_dir = root / 'dist' / f'RESP2_{args.tag}_portable' 
    stamp = datetime.now().strftime('%Y%m%d_%H%M') 
    release_dir = root / 'releases' / f'RESP2_{args.tag}_{stamp}' 
    release_dir.parent.mkdir(parents=True, exist_ok=True) 
    if release_dir.exists(): 
        shutil.rmtree(release_dir) 
    shutil.copytree(dist_dir, release_dir) 
    archive = shutil.make_archive(str(release_dir), 'zip', root_dir=str(release_dir.parent), base_dir=release_dir.name) 
    print('Release folder:', release_dir) 
    print('Release zip:', archive) 
 
if __name__ == '__main__': 
    main()
