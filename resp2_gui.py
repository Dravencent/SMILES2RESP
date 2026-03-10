#!/usr/bin/env python3 
import argparse 
import pathlib 
 
from resp2_core.generator import generate_gjf_file 
from resp2_desktop import run_gui 
 
DEFAULT_NPROC = '96' 
DEFAULT_MEM = '384GB' 
DEFAULT_TASK = 'TZVP' 
DEFAULT_FUNCTIONAL = 'B3LYP' 
DEFAULT_BASIS = 'def2TZVP' 
DEFAULT_EXTRA = 'em=GD3BJ' 
DEFAULT_CHARGE = '0' 
DEFAULT_MULTIPLICITY = '1' 
DEFAULT_SOLVENT = 'Ethanol' 
 
def parse_args(): 
    parser = argparse.ArgumentParser(description='RESP2 Gaussian GJF GUI and batch tool') 
    parser.add_argument('--batch', action='store_true', help='Run in batch mode') 
    parser.add_argument('--smiles', default='') 
    parser.add_argument('--outdir', default='.') 
    parser.add_argument('--names', default='common_names.tsv') 
    parser.add_argument('--filename', default='') 
    parser.add_argument('--title', default='RESP2 job') 
    parser.add_argument('--nproc', default=DEFAULT_NPROC) 
    parser.add_argument('--mem', default=DEFAULT_MEM) 
    parser.add_argument('--opt-basis', default=DEFAULT_TASK) 
    parser.add_argument('--functional', default=DEFAULT_FUNCTIONAL) 
    parser.add_argument('--sp-basis', default=DEFAULT_BASIS) 
    parser.add_argument('--extra', default=DEFAULT_EXTRA) 
    parser.add_argument('--charge', default=DEFAULT_CHARGE) 
    parser.add_argument('--mult', default=DEFAULT_MULTIPLICITY) 
    parser.add_argument('--solvent', default=DEFAULT_SOLVENT) 
    return parser.parse_args() 
 
def main(): 
    args = parse_args() 
    if args.batch: 
        names_path = pathlib.Path(args.names).resolve() 
        output_path, molecule_name, canonical, title_text = generate_gjf_file(args.smiles, args.outdir, names_path, args.filename, args.title, args.nproc, args.mem, args.opt_basis, args.functional, args.sp_basis, args.extra, args.charge, args.mult, args.solvent) 
        print(f'Output: {output_path}') 
        print(f'Molecule: {molecule_name}') 
        print(f'Canonical: {canonical}') 
        print(f'Title: {title_text}') 
        return 
    run_gui() 
 
if __name__ == '__main__': 
    main()
