import argparse 
import pathlib 
 
def rewrite_line(text, prefix, newline): 
    return '\n'.join([newline if line.startswith(prefix) else line for line in text.splitlines()]) + '\n' 
 
def main(): 
    parser = argparse.ArgumentParser() 
    parser.add_argument('--display', required=True) 
    parser.add_argument('--tag', required=True) 
    args = parser.parse_args() 
    root = pathlib.Path(__file__).resolve().parent 
    desktop = root / 'resp2_desktop.py' 
    text = desktop.read_text(encoding='utf-8') 
    text = rewrite_line(text, 'APP_TITLE = ', f'APP_TITLE = ''RESP2 Gaussian GJF Generator {args.display}''') 
    text = rewrite_line(text, 'VERSION_TEXT = ', f'VERSION_TEXT = ''{args.display} software / tag {args.tag}''') 
    desktop.write_text(text, encoding='utf-8') 
    (root / 'VERSION').write_text(args.display + '\n', encoding='utf-8') 
    print('Updated', args.display, args.tag) 
 
if __name__ == '__main__': 
    main()
