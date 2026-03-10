import pathlib 
import re 
 
from rdkit import Chem 
from rdkit.Chem import AllChem 
from rdkit.Chem import rdMolDescriptors
from openpyxl import load_workbook 
 
SOLVENT_DATA = [ 
    ('None', '-'), 
    ('Water', '78.3553'), 
    ('Acetonitrile', '35.688'), 
    ('Methanol', '32.613'), 
    ('Ethanol', '24.852'), 
    ('Acetone', '20.493'), 
    ('1,2-DichloroEthane', '10.125'), 
    ('DiChloroMethane', '8.93'), 
    ('Chloroform', '4.7113'), 
    ('TetraHydroFuran', '7.4257'), 
    ('DiMethylSulfoxide', '46.826'), 
    ('N,N-DiMethylFormamide', '37.219'), 
    ('Benzene', '2.2706'), 
    ('Toluene', '2.3741'), 
    ('CycloHexane', '2.0165'), 
    ('n-Hexane', '1.8819'), 
    ('n-Heptane', '1.9113'), 
    ('n-Octane', '1.9406'), 
    ('n-Decane', '1.9846'), 
    ('CarbonTetraChloride', '2.2280'), 
    ('Aniline', '6.8882'), 
    ('AceticAcid', '6.2528'), 
    ('FormicAcid', '51.1'), 
    ('DiethylEther', '4.2400'), 
    ('EthylEthanoate', '6.02'), 
    ('Propanol', '20.5237'), 
    ('IsoPropanol', '19.2645'), 
    ('Pyridine', '12.9776'), 
    ('NitroMethane', '36.5623'), 
] 
SOLVENT_OPTIONS = [('None (no scrf)' if key == 'None' else f'{key} (eps={eps})') for key, eps in SOLVENT_DATA] 
SOLVENT_KEY_FROM_OPTION = {option: key for option, (key, _eps) in zip(SOLVENT_OPTIONS, SOLVENT_DATA)}
 
def canonicalize_smiles(smiles): 
    molecule = Chem.MolFromSmiles(smiles) 
    if molecule is None: 
        raise ValueError(f'Invalid SMILES: {smiles}') 
    return Chem.MolToSmiles(molecule, canonical=True) 
 
def sanitize_name(text): 
    tokens = re.findall(r'[A-Za-z0-9]+', text) 
    if not tokens: 
        return 'molecule' 
    return '_'.join(tokens) 
 
def load_name_map(path): 
    data = {} 
    name_path = pathlib.Path(path) 
    if not name_path.exists(): 
        return data 
    for raw_line in name_path.read_text(encoding='utf-8').splitlines(): 
        line = raw_line.strip() 
        if (not line) or line.startswith('#') or ',' not in line: 
            continue 
        parts = [item.strip() for item in line.split(',', 2)] 
        if len(parts) < 2: 
            continue 
        canonical = canonicalize_smiles(parts[0]) 
        data[canonical] = {'name': parts[1], 'alias': parts[2] if len(parts) == 3 else ''} 
    return data 
 
def suggest_name(canonical_smiles, name_map): 
    item = name_map.get(canonical_smiles) 
    if item: 
        alias = item.get('alias', '').strip() 
        if alias: 
            return sanitize_name(alias), item.get('name', alias) 
        return sanitize_name(item.get('name', 'molecule')), item.get('name', 'molecule') 
    formula = rdMolDescriptors.CalcMolFormula(Chem.MolFromSmiles(canonical_smiles)) 
    return f'molecule_{formula.lower()}', f'unknown_{formula.lower()}'
 
def generate_3d_mol(smiles): 
    molecule = Chem.MolFromSmiles(smiles) 
    if molecule is None: 
        raise ValueError(f'Invalid SMILES: {smiles}') 
    molecule = Chem.AddHs(molecule) 
    params = AllChem.ETKDGv3() 
    params.randomSeed = 42 
    if AllChem.EmbedMolecule(molecule, params) != 0: 
        raise RuntimeError('RDKit failed to build a 3D conformer') 
    if AllChem.UFFOptimizeMolecule(molecule) not in (0, 1): 
        raise RuntimeError('RDKit UFF optimization failed') 
    return molecule 
 
def format_coordinates(molecule): 
    conf = molecule.GetConformer() 
    lines = [] 
    for atom in molecule.GetAtoms(): 
        pos = conf.GetAtomPosition(atom.GetIdx()) 
        lines.append(f'{atom.GetSymbol()} {pos.x:.8f} {pos.y:.8f} {pos.z:.8f}') 
    return chr(10).join(lines) 
 
def parse_solvent_keyword(solvent_text): 
    text = str(solvent_text).strip() 
    if not text: 
        return 'None' 
    if text in SOLVENT_KEY_FROM_OPTION: 
        return SOLVENT_KEY_FROM_OPTION[text] 
    if text.lower().startswith('none'): 
        return 'None' 
    if ' (eps=' in text: 
        return text.split(' (eps=', 1)[0].strip() 
    return text 
 
def solvent_epsilon_text(solvent_text): 
    keyword = parse_solvent_keyword(solvent_text) 
    for key, epsilon in SOLVENT_DATA: 
        if key.lower() == keyword.lower(): 
            return epsilon 
    return '-'
 
def build_route_line(task_type, functional, basis_set, extra_keywords, solvent): 
    opt_basis = task_type.strip() 
    func = functional.strip() 
    sp_basis = basis_set.strip() 
    extra = extra_keywords.strip() 
    solvent_keyword = parse_solvent_keyword(solvent).lower() 
    if not opt_basis or not func or not sp_basis: 
        raise ValueError('Functional/opt basis/sp basis cannot be empty') 
    if (not solvent_keyword) or solvent_keyword == 'none': 
        raise ValueError('RESP2 solvent cannot be None') 
    shared = [extra] if extra else [] 
    opt_chunks = [f'{func}/{opt_basis}', *shared, 'opt'] 
    gas_chunks = [f'{func}/{sp_basis}', *shared, 'geom=allcheck'] 
    solv_chunks = [f'{func}/{sp_basis}', *shared, f'scrf=solvent={solvent_keyword}', 'geom=allcheck'] 
    return {'opt': '# ' + ' '.join(opt_chunks), 'gas': '# ' + ' '.join(gas_chunks), 'solv': '# ' + ' '.join(solv_chunks)} 
 
def build_gjf_text(title, coordinates, nproc, mem, route_lines, charge, multiplicity): 
    lines = [ 
        f'%nprocshared={nproc}', 
        f'%mem={mem}', 
        '%chk=opt.chk', 
        route_lines['opt'], 
        '', 
        title, 
        '', 
        f'{charge} {multiplicity}', 
        coordinates, 
        '', 
        '--link1--', 
        '%oldchk=opt.chk', 
        '%chk=SP_gas.chk', 
        route_lines['gas'], 
        '', 
        '', 
        '--link1--', 
        '%oldchk=opt.chk', 
        '%chk=SP_solv.chk', 
        route_lines['solv'], 
    ] 
    return chr(10).join(lines) + chr(10) * 3
 
def unique_output_path(output_dir, base_name): 
    first = output_dir / f'{base_name}.gjf' 
    if not first.exists(): 
        return first 
    index = 2 
    while True: 
        candidate = output_dir / f'{base_name}_{index}.gjf' 
        if not candidate.exists(): 
            return candidate 
        index += 1 
 
def generate_gjf_file(smiles, outdir, names_path, filename, title, nproc, mem, opt_basis, functional, sp_basis, extra, charge, multiplicity, solvent): 
    output_dir = pathlib.Path(outdir).resolve() 
    output_dir.mkdir(parents=True, exist_ok=True) 
    canonical = canonicalize_smiles(smiles.strip()) 
    name_map = load_name_map(pathlib.Path(names_path)) 
    suggested_name, molecule_name = suggest_name(canonical, name_map) 
    base_name = sanitize_name(filename.strip()) if filename.strip() else suggested_name 
    title_text = title.strip() if title.strip() else base_name 
    nproc_value = int(str(nproc).strip()) 
    if nproc_value < 1: 
        raise ValueError('nprocshared must be positive') 
    mem_value = str(mem).strip() 
    if not mem_value: 
        raise ValueError('memory cannot be empty') 
    charge_value = int(str(charge).strip()) 
    multiplicity_value = int(str(multiplicity).strip()) 
    route_lines = build_route_line(opt_basis, functional, sp_basis, extra, solvent) 
    coordinates = format_coordinates(generate_3d_mol(canonical)) 
    output_path = unique_output_path(output_dir, base_name) 
    text = build_gjf_text(title_text, coordinates, nproc_value, mem_value, route_lines, charge_value, multiplicity_value) 
    output_path.write_text(text, encoding='utf-8') 
    return output_path, molecule_name, canonical, title_text


def load_batch_rows_from_workbook(workbook_path):
    workbook = load_workbook(filename=pathlib.Path(workbook_path), read_only=True, data_only=True)
    sheet = workbook.worksheets[0]
    rows = []
    for row_number, values in enumerate(sheet.iter_rows(values_only=True), start=1):
        first = values[0] if len(values) > 0 else None
        second = values[1] if len(values) > 1 else None
        smiles = "" if first is None else str(first).strip()
        filename = "" if second is None else str(second).strip()
        if row_number == 1 and smiles.lower() == "smiles" and filename.lower() == "filename":
            continue
        if not smiles and not filename:
            continue
        rows.append({"row_number": row_number, "smiles": smiles, "filename": filename})
    workbook.close()
    return rows

def run_batch_generation(rows, outdir, names_path, title, nproc, mem, opt_basis, functional, sp_basis, extra, charge, multiplicity, solvent):
    results = []
    success_count = 0
    failure_count = 0
    for row in rows:
        try:
            output_path, molecule_name, canonical, title_text = generate_gjf_file(row.get("smiles", ""), outdir, names_path, row.get("filename", ""), title, nproc, mem, opt_basis, functional, sp_basis, extra, charge, multiplicity, solvent)
            success_count += 1
            results.append({"row_number": row.get("row_number"), "smiles": row.get("smiles", ""), "filename": row.get("filename", ""), "status": "generated", "output_path": str(output_path), "molecule_name": molecule_name, "canonical": canonical, "title": title_text, "error": ""})
        except Exception as exc:
            failure_count += 1
            results.append({"row_number": row.get("row_number"), "smiles": row.get("smiles", ""), "filename": row.get("filename", ""), "status": "failed", "output_path": "", "molecule_name": "", "canonical": "", "title": "", "error": str(exc)})
    return results, {"total_count": len(rows), "success_count": success_count, "failure_count": failure_count}
