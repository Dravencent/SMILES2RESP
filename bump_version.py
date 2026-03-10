import argparse 
import pathlib 
import re 
 
def rewrite_line(text, prefix, newline): 
    lines = text.splitlines() 
    out = [] 
    for line in lines: 
        out.append(newline if line.startswith(prefix) else line) 
    return '\n'.join(out) + '\n' 
 
def main(): 
    ap = argparse.ArgumentParser() 
    ap.add_argument('--display', required=True) 
    ap.add_argument('--tag', required=True) 
    args = ap.parse_args() 
    root = pathlib.Path(__file__).resolve().parent 
    gui = root / 'resp2_gui.py' 
    text = gui.read_text(encoding='utf-8') 
    q = chr(39) 
    title_line = 'APP_TITLE = ' + q + f'RESP2 Gaussian GJF Generator {args.display}' + q 
    version_line = 'VERSION_TEXT = ' + q + f'{args.display} software / tag {args.tag}' + q 
    text = rewrite_line(text, 'APP_TITLE = ', title_line) 
    text = rewrite_line(text, 'VERSION_TEXT = ', version_line) 
    text = re.sub(r'RESP2_cli_v\d+\.exe', f'RESP2_cli_{args.tag}.exe', text) 
    gui.write_text(text, encoding='utf-8') 
    for name in ('RESP2_v100_portable.spec', 'RESP2_cli_v100.spec'): 
        src = root / name 
        if src.exists(): 
            dst = root / name.replace('v100', args.tag) 
            dst.write_text(src.read_text(encoding='utf-8').replace('v100', args.tag), encoding='utf-8') 
    (root / 'VERSION').write_text(args.display + '\n', encoding='utf-8') 
    print('Updated', args.display, args.tag) 
 
if __name__ == '__main__': 
    main()
