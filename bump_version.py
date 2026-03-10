import argparse 
import pathlib 
import re 
 
def rewrite_line(text, prefix, newline): 
    lines = text.splitlines() 
    out = [] 
    for line in lines: 
        if line.startswith(prefix): 
            out.append(newline) 
        else: 
            out.append(line) 
    return '\n'.join(out) + '\n' 
 
def pick_template(root, pattern, fallback): 
    cand = sorted(root.glob(pattern)) 
    if cand: 
        return cand[-1] 
    fb = root / fallback 
    if fb.exists(): 
        return fb 
    raise SystemExit(f'missing template for {pattern}') 
 
def main(): 
    ap = argparse.ArgumentParser() 
    ap.add_argument('--display', required=True, help='e.g. v2.6') 
    ap.add_argument('--tag', required=True, help='e.g. v260') 
    args = ap.parse_args() 
    root = pathlib.Path(__file__).resolve().parent 
    gui = root / 'resp2_gui.py' 
    s = gui.read_text(encoding='utf-8') 
    title_line = "APP_TITLE = 'RESP2 Gaussian GJF Generator {}'".format(args.display, args.tag) 
    version_line = "VERSION_TEXT = '{} software / tag {}'".format(args.display) 
    s = rewrite_line(s, 'APP_TITLE = ', title_line) 
    s = rewrite_line(s, 'VERSION_TEXT = ', version_line) 
    s = re.sub(r"RESP2_cli_v\d+\.exe", f"RESP2_cli_{args.tag}.exe", s) 
    gui.write_text(s, encoding='utf-8') 
    src_cli = pick_template(root, 'RESP2_cli_v*.spec', 'RESP2_cli_v100.spec') 
    src_port = pick_template(root, 'RESP2_v*_portable.spec', 'RESP2_v100_portable.spec') 
    old_cli_tag = src_cli.stem.replace('RESP2_cli_', '') 
    old_port_tag = src_port.stem.replace('RESP2_', '').replace('_portable', '') 
    cli_out = root / ('RESP2_cli_{}.spec'.format(args.tag)) 
    port_out = root / ('RESP2_{}_portable.spec'.format(args.tag)) 
    cli_out.write_text(src_cli.read_text(encoding='utf-8').replace(old_cli_tag, args.tag), encoding='utf-8') 
    port_out.write_text(src_port.read_text(encoding='utf-8').replace(old_port_tag, args.tag), encoding='utf-8') 
    print('Updated:', args.display, args.tag) 
    print('CLI template:', src_cli.name) 
    print('Portable template:', src_port.name) 
 
if __name__ == '__main__': 
    main()
