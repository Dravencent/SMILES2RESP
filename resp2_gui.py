#!/usr/bin/env python3  
import argparse  
import json  
import pathlib  
import re  
import shutil  
import sys  
from datetime import datetime  
import tkinter as tk  
from tkinter import filedialog  
from tkinter import messagebox  
from tkinter import scrolledtext  
from tkinter import ttk  
  
from rdkit import Chem  
from rdkit.Chem import AllChem  
from rdkit.Chem import rdMolDescriptors  
  
APP_TITLE = 'RESP2 Gaussian GJF Generator v1.1'
TEAM_NAME = '\u5317\u4eac\u7406\u5de5\u5927\u5b66\u5148\u8fdb\u80fd\u6e90\u6750\u6599\u53ca\u667a\u80fd\u7535\u6c60\u521b\u65b0\u56e2\u961f'  
DEVELOPERS = '\u6e5b\u715c\uff0c\u9648\u6960\uff0c\u9648\u4eba\u6770'  
RELEASE_DATE = '2026-03-10'  
VERSION_TEXT = 'v1.1 software / tag v110'
LICENSE_TEXT = 'MIT License'  
CONTACT_EMAIL = '632275830@qq.com'  
PROJECT_HOME = 'https://github.com/Dravencent/RESP2'
TEAM_HOME = 'https://bit-battery.com.cn/index.php'
SOLVENT_SOURCE = 'https://www.conflex.co.jp/gaussian_support/scrf.php'  
  
DEFAULT_NPROC = '96'  
DEFAULT_MEM = '384GB'  
DEFAULT_TASK = 'TZVP'  
DEFAULT_FUNCTIONAL = 'B3LYP'  
DEFAULT_BASIS = 'def2TZVP'  
DEFAULT_EXTRA = 'em=GD3BJ'  
DEFAULT_CHARGE = '0'  
DEFAULT_MULTIPLICITY = '1'  
DEFAULT_SOLVENT = 'Ethanol'  
DEFAULT_THEME = 'dark'  
DEFAULT_LANGUAGE = 'en'  
UI_SETTINGS_FILE = '.resp2_ui_settings.json'  
LOGO_FILE = 'assets/ai4b_logo.png'  
  
CARD_BG = '#f7f9fc'  
ACCENT = '#0b5ed7'  
TITLE_COLOR = '#1f2a44'  
BODY_COLOR = '#2e3a59'  
  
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
SOLVENT_OPTIONS = [('None (no scrf)' if k == 'None' else f'{k} (eps={e})') for k, e in SOLVENT_DATA]  
SOLVENT_KEY_FROM_OPTION = {opt: k for opt, (k, _e) in zip(SOLVENT_OPTIONS, SOLVENT_DATA)}  
FUNCTIONAL_OPTIONS = ['b3lyp', 'm06-2x', 'wb97xd', 'pbe0', 'blyp', 'bp86', 'tpssh', 'hf', 'mp2']  
BASIS_OPTIONS = ['6-31g(d)', '6-31+g(d,p)', '6-311g(d,p)', 'def2svp', 'def2tzvp', 'cc-pvdz', 'cc-pvtz', 'aug-cc-pvdz']  
  
def resource_path(rel_path):  
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):  
        return pathlib.Path(sys._MEIPASS) / rel_path  
    return pathlib.Path(__file__).resolve().parent / rel_path  
  
def app_base_dir():
    if getattr(sys, "frozen", False):
        return pathlib.Path(sys.executable).resolve().parent
    return pathlib.Path(__file__).resolve().parent

def settings_path():
    return pathlib.Path.home() / UI_SETTINGS_FILE

def canonicalize_smiles(smiles):  
    mol = Chem.MolFromSmiles(smiles)  
    if mol is None:  
        raise ValueError(f'Invalid SMILES: {smiles}')  
    return Chem.MolToSmiles(mol, canonical=True)  
  
def sanitize_name(text):  
    tokens = re.findall(r'[A-Za-z0-9]+', text)  
    if not tokens:  
        return 'molecule'  
    return '_'.join(tokens)  
  
def load_name_map(path):  
    data = {}  
    if not path.exists():  
        return data  
    for raw_line in path.read_text(encoding='utf-8').splitlines():  
        line = raw_line.strip()  
        if not line or line.startswith('#') or ',' not in line:  
            continue  
        parts = [p.strip() for p in line.split(',')]  
        if len(parts) < 2:  
            continue  
        canonical = canonicalize_smiles(parts[0])  
        name = parts[1]  
        alias = parts[2] if len(parts) >= 3 else ''  
        data[canonical] = {'name': name, 'alias': alias}  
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
    mol = Chem.MolFromSmiles(smiles)  
    if mol is None:  
        raise ValueError(f'Invalid SMILES: {smiles}')  
    mol = Chem.AddHs(mol)  
    params = AllChem.ETKDGv3()  
    params.randomSeed = 42  
    if AllChem.EmbedMolecule(mol, params) != 0:  
        raise RuntimeError('RDKit failed to build a 3D conformer')  
    if AllChem.UFFOptimizeMolecule(mol) not in (0, 1):  
        raise RuntimeError('RDKit UFF optimization failed')  
    return mol  
  
def format_coordinates(mol):  
    conf = mol.GetConformer()  
    lines = []  
    for atom in mol.GetAtoms():  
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
    for k, eps in SOLVENT_DATA:  
        if k.lower() == keyword.lower():  
            return eps  
    return '-'  
  
def build_route_line(task_type,functional,basis_set,extra_keywords,solvent):
    opt_basis=task_type.strip()
    func=functional.strip()
    sp_basis=basis_set.strip()
    extra=extra_keywords.strip()
    solv=parse_solvent_keyword(solvent).lower()
    if not opt_basis or not func or not sp_basis:
        raise ValueError('Functional/opt basis/sp basis cannot be empty')
    if not solv or solv=='none':
        raise ValueError('RESP2 solvent cannot be None')
    shared=[extra] if extra else []
    opt_chunks=[f'{func}/{opt_basis}',*shared,'opt']
    gas_chunks=[f'{func}/{sp_basis}',*shared,'geom=allcheck']
    solv_chunks=[f'{func}/{sp_basis}',*shared,f'scrf=solvent={solv}','geom=allcheck']
    return {
        'opt': '# '+ ' '.join(opt_chunks),
        'gas': '# '+ ' '.join(gas_chunks),
        'solv': '# '+ ' '.join(solv_chunks),
    }

def build_gjf_text(title,coordinates,nproc,mem,route_lines,charge,multiplicity):
    lines=[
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
        '',
        '',
    ]
    return chr(10).join(lines)

def unique_output_path(output_dir, base_name):  
    first = output_dir / f'{base_name}.gjf'  
    if not first.exists():  
        return first  
    idx = 2  
    while True:  
        candidate = output_dir / f'{base_name}_{idx}.gjf'  
        if not candidate.exists():  
            return candidate  
        idx += 1  
  
def generate_gjf_file(smiles, outdir, names_path, filename, title, nproc, mem, opt_basis, functional, sp_basis, extra, charge, multiplicity, solvent):  
    output_dir = pathlib.Path(outdir).resolve()  
    output_dir.mkdir(parents=True, exist_ok=True)  
    canonical = canonicalize_smiles(smiles.strip())  
    name_map = load_name_map(pathlib.Path(names_path))  
    suggested_name, molecule_name = suggest_name(canonical, name_map)  
    base_name = sanitize_name(filename.strip()) if filename.strip() else suggested_name
    title_text = title.strip() if title.strip() else base_name  
    nproc_v = int(str(nproc).strip())  
    if nproc_v < 1:  
        raise ValueError('nprocshared must be positive')  
    mem_v = str(mem).strip()  
    if not mem_v:  
        raise ValueError('memory cannot be empty')  
    charge_v = int(str(charge).strip())  
    multi_v = int(str(multiplicity).strip())  
    route_lines = build_route_line(opt_basis, functional, sp_basis, extra, solvent)  
    coords = format_coordinates(generate_3d_mol(canonical))  
    output_path = unique_output_path(output_dir, base_name)  
    
    
    text = build_gjf_text(title_text, coords, nproc_v, mem_v, route_lines, charge_v, multi_v)  
    output_path.write_text(text, encoding='utf-8')  
    return output_path, molecule_name, canonical, title_text 
  
class SmilesToGjfApp:  
 
 
    def __init__(self, root): 
        self.root = root 
        self.root.title(APP_TITLE) 
        self.root.geometry('1280x860') 
        self.root.minsize(1140, 780) 
        self.names_file = resource_path('common_names.tsv') 
        self.ui_settings_path = settings_path() 
        self.theme_palettes = { 
            'dark': {'root_bg': '#111a22', 'card_bg': '#1a2630', 'title': '#eef5f4', 'text': '#b8c7ca', 'accent': '#79c8b5', 'input_bg': '#152028', 'input_fg': '#eef5f2'}, 
            'light': {'root_bg': '#edf3f1', 'card_bg': '#f8fcfa', 'title': '#2c4349', 'text': '#5e7178', 'accent': '#7bc9b6', 'input_bg': '#ffffff', 'input_fg': '#2c4349'}, 
        } 
        self.ui_text = { 
            'en': {'generate_tab': 'Generate', 'about_tab': 'About', 'settings_tab': 'Settings', 'ready': 'Ready.', 'theme': 'Theme', 'language': 'Language', 'theme_apply': 'Apply', 'title_hint': 'Queue geometry, inspect the route chain, and ship a clean RESP2 Gaussian deck.', 'profile_name': 'Profile name', 'save_profile': 'Save profile', 'load_profile': 'Load profile', 'profile_ok': 'Profile saved/loaded.', 'cmd_preview': 'Launch command preview', 'copy_cmd': 'Copy command', 'copy_route': 'Copy route'}, 
            'zh': {'generate_tab': '生成', 'about_tab': '关于', 'settings_tab': '设置', 'ready': '就绪。', 'theme': '主题', 'language': '语言', 'theme_apply': '应用', 'title_hint': '基于 RDKit 的 SMILES 到 Gaussian GJF 生成流程。', 'profile_name': '预设名称', 'save_profile': '保存预设', 'load_profile': '加载预设', 'profile_ok': '预设保存/加载完成。', 'cmd_preview': '批处理命令预览', 'copy_cmd': '复制命令', 'copy_route': '复制路由行'}, 
        } 
        self._load_ui_settings() 
        self._init_vars() 
        self._setup_style() 
        self._build_ui() 
        self._apply_language() 
        self._apply_theme() 
        for var in (self.solvent_var, self.task_var, self.functional_var, self.basis_var, self.extra_var): 
            var.trace_add('write', self.on_solvent_change) 
        self.update_solvent_hint() 
        self.update_route_preview() 
        self.update_batch_preview() 
        self._load_recent_history()
        self.log(self.tr('ready')) 

 
 
    def _init_vars(self):
        base = app_base_dir()
        self.smiles_var = tk.StringVar()
        self.outdir_var = tk.StringVar(value=str(base))
        self.filename_var = tk.StringVar()
        self.title_var = tk.StringVar(value='RESP2 job')
        self.chk_dir_var = self.title_var
        self.nproc_var = tk.StringVar(value=DEFAULT_NPROC)
        self.mem_var = tk.StringVar(value=DEFAULT_MEM)
        self.task_var = tk.StringVar(value=DEFAULT_TASK)
        self.functional_var = tk.StringVar(value=DEFAULT_FUNCTIONAL)
        self.basis_var = tk.StringVar(value=DEFAULT_BASIS)
        self.extra_var = tk.StringVar(value=DEFAULT_EXTRA)
        self.charge_var = tk.StringVar(value=DEFAULT_CHARGE)
        self.multi_var = tk.StringVar(value=DEFAULT_MULTIPLICITY)
        self.solvent_var = tk.StringVar(value='Ethanol (eps=24.852)')
        self.solvent_hint_var = tk.StringVar(value='Solvent applies only to the second link1 RESP2 step.')
        self.route_preview_var = tk.StringVar(value='')
        self.batch_preview_var = tk.StringVar(value='')
        self.info_var = tk.StringVar(value='Input SMILES, then Analyze, Preview, and Generate.')
        self.theme_var = tk.StringVar(value=self.ui_state.get('theme', DEFAULT_THEME))
        self.lang_var = tk.StringVar(value='en')
        self.theme_display_var = tk.StringVar()
        self.lang_display_var = tk.StringVar()
        self.profile_name_var = tk.StringVar(value='default')
        self.preview_status_var = tk.StringVar(value='No preview yet.')
        self.batch_outdir_var = tk.StringVar(value=str(base))
        self.batch_status_var = tk.StringVar(value='No batch jobs yet.')
    def _setup_style(self): 
        self.style = ttk.Style() 
        self.style.theme_use('clam') 
        self.style.configure('Root.TFrame', background='#111a22') 
        self.style.configure('Card.TFrame', background='#1d2b34', borderwidth=1, relief='solid') 
        self.style.configure('Title.TLabel', background='#111a22', foreground='#eef5f4', font=('Bahnschrift', 20, 'bold')) 
        self.style.configure('Hint.TLabel', background='#111a22', foreground='#b8c9e6', font=('Bahnschrift', 10)) 
        self.style.configure('CardTitle.TLabel', background='#1d2b34', foreground='#eef5f4', font=('Bahnschrift SemiBold', 11, 'bold')) 
        self.style.configure('TNotebook', background='#111a22', borderwidth=0) 
        self.style.configure('TNotebook.Tab', font=('Bahnschrift', 10, 'bold'), padding=(14, 8)) 
        self.style.map('TNotebook.Tab', background=[('selected', '#79c8b5')], foreground=[('selected', '#ffffff')]) 
        self.style.configure('TButton', padding=(10, 6), font=('Bahnschrift', 10)) 
        self.style.configure('Primary.TButton', padding=(12, 7), font=('Bahnschrift SemiBold', 10, 'bold')) 
        self.style.configure('Secondary.TButton', padding=(10, 6), font=('Bahnschrift', 10)) 
        self.style.configure('Treeview', rowheight=24, font=('Bahnschrift', 9)) 
        self.style.configure('Treeview.Heading', font=('Bahnschrift SemiBold', 9, 'bold'))

 
    def _build_ui(self): 
        root_frame = ttk.Frame(self.root, style='Root.TFrame', padding=16) 
        root_frame.pack(fill='both', expand=True) 
        header = ttk.Frame(root_frame, style='Root.TFrame') 
        header.pack(fill='x') 
        self.logo_label = ttk.Label(header, text='RESP2', style='CardTitle.TLabel') 
        self.logo_label.pack(side='left', padx=(0, 10)) 
        self.title_label = ttk.Label(header, text=APP_TITLE, style='Title.TLabel') 
        self.title_label.pack(side='left', anchor='w') 
        self.subtitle_label = ttk.Label(root_frame, text='Queue geometry, inspect the route chain, and ship a clean RESP2 Gaussian deck.', style='Hint.TLabel') 
        self.subtitle_label.pack(anchor='w', pady=(3, 10)) 
        self.notebook = ttk.Notebook(root_frame) 
        self.notebook.pack(fill='both', expand=True) 
        self.gen_tab = ttk.Frame(self.notebook, style='Root.TFrame') 
        self.batch_tab = ttk.Frame(self.notebook, style='Root.TFrame') 
        self.about_tab = ttk.Frame(self.notebook, style='Root.TFrame') 
        self.settings_tab = ttk.Frame(self.notebook, style='Root.TFrame') 
        self.notebook.add(self.gen_tab, text='Generate') 
        self.notebook.add(self.batch_tab, text='Batch Center') 
        self.notebook.add(self.about_tab, text='About') 
        self.notebook.add(self.settings_tab, text='Settings') 
        self._build_generate_tab() 
        self._build_batch_tab() 
        self._build_about_tab() 
        self._build_settings_tab()

    def _build_generate_tab(self): 
        container = ttk.Frame(self.gen_tab, style='Root.TFrame', padding=(0, 6, 0, 0)) 
        container.pack(fill='both', expand=True) 
        container.grid_columnconfigure(0, weight=3) 
        container.grid_columnconfigure(1, weight=2) 
        container.grid_rowconfigure(0, weight=1) 
        left = ttk.Frame(container, style='Root.TFrame') 
        left.grid(row=0, column=0, sticky='nsew', padx=(0, 8)) 
        right = ttk.Frame(container, style='Root.TFrame') 
        right.grid(row=0, column=1, sticky='nsew') 
        in_card = ttk.Frame(left, style='Card.TFrame', padding=12) 
        in_card.pack(fill='x', pady=(0, 8)) 
        ttk.Label(in_card, text='Mission setup', style='CardTitle.TLabel').grid(row=0, column=0, sticky='w', columnspan=4, pady=(0, 8)) 
        ttk.Label(in_card, text='SMILES').grid(row=1, column=0, sticky='w') 
        ttk.Entry(in_card, textvariable=self.smiles_var).grid(row=2, column=0, columnspan=4, sticky='we', pady=(2, 8)) 
        ttk.Label(in_card, text='Output directory').grid(row=3, column=0, sticky='w') 
        ttk.Entry(in_card, textvariable=self.outdir_var).grid(row=4, column=0, columnspan=3, sticky='we', pady=(2, 8)) 
        ttk.Button(in_card, text='Browse', command=self.choose_outdir).grid(row=4, column=3, sticky='e', padx=(8, 0), pady=(2, 8)) 
        ttk.Label(in_card, text='File name (without .gjf)').grid(row=5, column=0, sticky='w') 
        ttk.Entry(in_card, textvariable=self.filename_var).grid(row=6, column=0, columnspan=4, sticky='we') 
        for c in range(4): 
            in_card.grid_columnconfigure(c, weight=1) 
        cfg_card = ttk.Frame(left, style='Card.TFrame', padding=12) 
        cfg_card.pack(fill='x', pady=(0, 8)) 
        ttk.Label(cfg_card, text='Route deck', style='CardTitle.TLabel').grid(row=0, column=0, sticky='w', columnspan=4, pady=(0, 8)) 
        ttk.Label(cfg_card, text='nprocshared').grid(row=1, column=0, sticky='w') 
        ttk.Entry(cfg_card, textvariable=self.nproc_var).grid(row=2, column=0, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='Memory').grid(row=1, column=1, sticky='w') 
        ttk.Entry(cfg_card, textvariable=self.mem_var).grid(row=2, column=1, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='Charge').grid(row=1, column=2, sticky='w') 
        ttk.Entry(cfg_card, textvariable=self.charge_var).grid(row=2, column=2, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='Multiplicity').grid(row=1, column=3, sticky='w') 
        ttk.Entry(cfg_card, textvariable=self.multi_var).grid(row=2, column=3, sticky='we') 
        ttk.Label(cfg_card, text='Title line (GJF line 6)').grid(row=3, column=0, sticky='w', pady=(8, 0)) 
        ttk.Entry(cfg_card, textvariable=self.chk_dir_var).grid(row=4, column=0, columnspan=3, sticky='we', pady=(2, 0), padx=(0, 8)) 
        ttk.Button(cfg_card, text='Use file name', command=self.sync_title_from_filename).grid(row=4, column=3, sticky='e', pady=(2, 0)) 
        ttk.Label(cfg_card, text='Opt basis').grid(row=5, column=0, sticky='w', pady=(8, 0)) 
        ttk.Combobox(cfg_card, textvariable=self.task_var, values=BASIS_OPTIONS).grid(row=6, column=0, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='Functional').grid(row=5, column=1, sticky='w', pady=(8, 0)) 
        ttk.Combobox(cfg_card, textvariable=self.functional_var, values=FUNCTIONAL_OPTIONS).grid(row=6, column=1, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='SP basis').grid(row=5, column=2, sticky='w', pady=(8, 0)) 
        ttk.Combobox(cfg_card, textvariable=self.basis_var, values=BASIS_OPTIONS).grid(row=6, column=2, sticky='we', padx=(0, 8)) 
        ttk.Label(cfg_card, text='RESP2 solvent').grid(row=5, column=3, sticky='w', pady=(8, 0)) 
        ttk.Combobox(cfg_card, textvariable=self.solvent_var, values=SOLVENT_OPTIONS).grid(row=6, column=3, sticky='we') 
        ttk.Label(cfg_card, text='Shared extra keywords').grid(row=7, column=0, sticky='w', pady=(8, 0)) 
        ttk.Entry(cfg_card, textvariable=self.extra_var).grid(row=8, column=0, columnspan=3, sticky='we', pady=(2, 0), padx=(0, 8)) 
        ttk.Button(cfg_card, text='Solvent table', command=self.show_solvent_table).grid(row=8, column=3, sticky='e', pady=(2, 0)) 
        ttk.Label(cfg_card, textvariable=self.solvent_hint_var, foreground=ACCENT).grid(row=9, column=0, columnspan=4, sticky='w', pady=(8, 0)) 
        for c in range(4): 
            cfg_card.grid_columnconfigure(c, weight=1) 
        action = ttk.Frame(left, style='Root.TFrame') 
        action.pack(fill='x', pady=(0, 8)) 
        ttk.Button(action, text='Analyze SMILES', command=self.analyze_smiles).pack(side='left') 
        ttk.Button(action, text='Generate GJF', command=self.generate_gjf, style='Primary.TButton').pack(side='left', padx=(8, 0))
        ttk.Button(action, text='Preview GJF', command=self.preview_gjf, style='Secondary.TButton').pack(side='left', padx=(8, 0)) 
        ttk.Button(action, text='Copy route', command=self.copy_route_line).pack(side='left', padx=(8, 0)) 
        ttk.Button(action, text='Copy command', command=self.copy_batch_command).pack(side='left', padx=(8, 0)) 
        ttk.Label(action, textvariable=self.info_var, foreground=ACCENT).pack(side='left', padx=(12, 0)) 
        right_top = ttk.Frame(right, style='Card.TFrame', padding=10) 
        right_top.pack(fill='x', pady=(0, 8)) 
        ttk.Label(right_top, text='Route chain preview', style='CardTitle.TLabel').pack(anchor='w') 
        ttk.Entry(right_top, textvariable=self.route_preview_var).pack(fill='x', pady=(4, 8)) 
        ttk.Label(right_top, text='Batch command preview', style='CardTitle.TLabel').pack(anchor='w') 
        ttk.Entry(right_top, textvariable=self.batch_preview_var).pack(fill='x', pady=(4, 0))
        preview_card = ttk.Frame(right, style='Card.TFrame', padding=10)
        preview_card.pack(fill='both', expand=True, pady=(0, 8))
        preview_head = ttk.Frame(preview_card, style='Card.TFrame')
        preview_head.pack(fill='x')
        ttk.Label(preview_head, text='RESP2 output preview', style='CardTitle.TLabel').pack(side='left')
        ttk.Button(preview_head, text='Copy preview', command=self.copy_result_preview, style='Secondary.TButton').pack(side='right')
        self.result_preview_box = scrolledtext.ScrolledText(preview_card, height=16, font=('Consolas', 10))
        self.result_preview_box.pack(fill='both', expand=True, pady=(6, 4))
        self.result_preview_box.insert('1.0', 'Press Preview GJF to inspect the exact RESP2 route deck before writing the file.')
        self.result_preview_box.configure(state='disabled')
        ttk.Label(preview_card, textvariable=self.preview_status_var, style='Hint.TLabel').pack(anchor='w')
        log_card = ttk.Frame(right, style='Card.TFrame', padding=10) 
        log_card.pack(fill='both', expand=True) 
        ttk.Label(log_card, text='Run log', style='CardTitle.TLabel').pack(anchor='w') 
        self.log_box = scrolledtext.ScrolledText(log_card, height=10, font=('Consolas', 10)) 
        self.log_box.pack(fill='both', expand=True, pady=(6, 0)) 

 
    def _build_about_tab(self): 
        card = ttk.Frame(self.about_tab, style='Card.TFrame', padding=14) 
        card.pack(fill='both', expand=True, pady=(8, 0)) 
        self.about_title_label = ttk.Label(card, text='RESP2 软件简介', style='CardTitle.TLabel') 
        self.about_title_label.pack(anchor='w') 
        about_text = ( 
            '软件定位' + chr(10) + 
            'RESP2 is a desktop tool that turns SMILES into Gaussian RESP2 input files.' + chr(10) + 
            'RDKit builds 3D coordinates first, then the app assembles optimization, gas-phase SP, and solvated SP sections.' + chr(10) + chr(10) + 
            '开发信息' + chr(10) + 
            f'Team: {TEAM_NAME}' + chr(10) + 
            f'Developers: {DEVELOPERS}' + chr(10) + 
            f'Date: {RELEASE_DATE}' + chr(10) + 
            f'Version: {VERSION_TEXT}' + chr(10) + 
            f'License: {LICENSE_TEXT}' + chr(10) + chr(10) + 
            '联系方式' + chr(10) + 
            f'Email: {CONTACT_EMAIL}' + chr(10) + 
            f'Project GitHub: {PROJECT_HOME}' + chr(10) + f'Team Website: {TEAM_HOME}' + chr(10) + chr(10) + 
            '参考资料' + chr(10) + 
            f'{SOLVENT_SOURCE}' 
        ) 
        self.about_box = scrolledtext.ScrolledText(card, width=120, height=30, font=('Bahnschrift', 10), foreground=BODY_COLOR) 
        self.about_box.pack(fill='both', expand=True, pady=(8, 0)) 
        self.about_box.insert('1.0', about_text) 
        self.about_box.configure(state='disabled')

    def tr(self, key): 
        return self.ui_text['en'].get(key, key)

 
    def _load_ui_settings(self): 
        self.ui_state = {'theme': DEFAULT_THEME} 
        if not self.ui_settings_path.exists(): 
            return 
        try: 
            data = json.loads(self.ui_settings_path.read_text(encoding='utf-8')) 
        except Exception: 
            return 
        theme = str(data.get('theme', DEFAULT_THEME)).strip().lower() 
        if theme in self.theme_palettes: 
            self.ui_state['theme'] = theme

 
    def _save_ui_settings(self): 
        data = {'theme': self.theme_var.get()} 
        try: 
            self.ui_settings_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8') 
        except Exception: 
            pass

 
    def _theme_choices(self): 
        return {'dark': 'Dark', 'light': 'Light'}

    def _lang_choices(self): 
        return {'en': ('English' if self.lang_var.get() == 'en' else '\u82f1\u6587'), 'zh': ('Chinese' if self.lang_var.get() == 'en' else '\u4e2d\u6587')}
    def on_theme_change(self): 
        label_to_code = {v: k for k, v in self._theme_choices().items()} 
        code = label_to_code.get(self.theme_display_var.get(), DEFAULT_THEME) 
        self.theme_var.set(code) 
        self._apply_theme() 
        self._save_ui_settings() 
    def on_lang_change(self): 
        label_to_code = {v: k for k, v in self._lang_choices().items()} 
        code = label_to_code.get(self.lang_display_var.get(), DEFAULT_LANGUAGE) 
        self.lang_var.set(code) 
        self._apply_language() 
        self._save_ui_settings() 
 
    def _apply_theme(self): 
        palette = self.theme_palettes.get(self.theme_var.get(), self.theme_palettes[DEFAULT_THEME]) 
        self.style.configure('Root.TFrame', background=palette['root_bg']) 
        self.style.configure('Card.TFrame', background=palette['card_bg']) 
        self.style.configure('Title.TLabel', background=palette['root_bg'], foreground=palette['title'], font=('Bahnschrift', 19, 'bold')) 
        self.style.configure('Hint.TLabel', background=palette['root_bg'], foreground=palette['text'], font=('Bahnschrift', 10)) 
        self.style.configure('CardTitle.TLabel', background=palette['card_bg'], foreground=palette['title'], font=('Bahnschrift SemiBold', 11, 'bold')) 
        self.style.configure('TNotebook', background=palette['root_bg'], borderwidth=0) 
        self.style.configure('TNotebook.Tab', font=('Bahnschrift', 10, 'bold'), padding=(14, 8)) 
        self.style.map('TNotebook.Tab', background=[('selected', palette['accent'])], foreground=[('selected', '#ffffff')]) 
        self.style.configure('TEntry', fieldbackground=palette['input_bg'], foreground=palette['input_fg']) 
        self.style.configure('TCombobox', fieldbackground=palette['input_bg'], foreground=palette['input_fg'])
        self.style.configure('TButton', padding=(10, 6), font=('Bahnschrift', 10))
        self.style.configure('Primary.TButton', padding=(12, 7), font=('Bahnschrift SemiBold', 10, 'bold'))
        self.style.configure('Secondary.TButton', padding=(10, 6), font=('Bahnschrift', 10))
        self.style.configure('Treeview', rowheight=24, font=('Bahnschrift', 9))
        self.style.configure('Treeview.Heading', font=('Bahnschrift SemiBold', 9, 'bold')) 
        self.root.configure(bg=palette['root_bg']) 
        if hasattr(self, 'log_box'): 
            self.log_box.configure(background=palette['input_bg'], foreground=palette['input_fg'], insertbackground=palette['input_fg']) 
        if hasattr(self, 'about_box'):
            self.about_box.configure(background=palette['input_bg'], foreground=palette['input_fg'], insertbackground=palette['input_fg'])
        if hasattr(self, 'history_list'):
            self.history_list.configure(background=palette['input_bg'], foreground=palette['input_fg'], selectbackground=palette['accent'])
        if hasattr(self, 'result_preview_box'):
            self.result_preview_box.configure(background=palette['input_bg'], foreground=palette['input_fg'], insertbackground=palette['input_fg'])
        if hasattr(self, 'batch_input_box'):
            self.batch_input_box.configure(background=palette['input_bg'], foreground=palette['input_fg'], insertbackground=palette['input_fg'])
        if hasattr(self, 'batch_log_box'):
            self.batch_log_box.configure(background=palette['input_bg'], foreground=palette['input_fg'], insertbackground=palette['input_fg']) 

 
 
    def _apply_language(self): 
        self.root.title(APP_TITLE) 
        self.notebook.tab(self.gen_tab, text='Generate') 
        self.notebook.tab(self.batch_tab, text='Batch Center')
        self.notebook.tab(self.about_tab, text='About') 
        self.notebook.tab(self.settings_tab, text='Settings') 
        self.subtitle_label.configure(text='Queue geometry, inspect the route chain, and ship a clean RESP2 Gaussian deck.') 
        if hasattr(self, 'settings_title_label'): 
            self.settings_title_label.configure(text='Settings') 
            self.theme_label.configure(text='Theme') 
            self.apply_theme_button.configure(text='Apply') 
            self.profile_name_label.configure(text='Profile name') 
            self.save_profile_button.configure(text='Save profile') 
            self.load_profile_button.configure(text='Load profile') 
        theme_choices = self._theme_choices() 
        self.theme_combo.configure(values=list(theme_choices.values())) 
        self.theme_display_var.set(theme_choices.get(self.theme_var.get(), theme_choices['dark']))

 
    def _build_settings_tab(self): 
        card = ttk.Frame(self.settings_tab, style='Card.TFrame', padding=14) 
        card.pack(fill='both', expand=True, pady=(8, 0), padx=8) 
        self.settings_title_label = ttk.Label(card, text='Settings', style='CardTitle.TLabel') 
        self.settings_title_label.grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 8)) 
        self.theme_label = ttk.Label(card, text='Theme') 
        self.theme_label.grid(row=1, column=0, sticky='w') 
        self.theme_combo = ttk.Combobox(card, textvariable=self.theme_display_var, state='readonly') 
        self.theme_combo.grid(row=1, column=1, sticky='we', padx=(8, 8)) 
        self.apply_theme_button = ttk.Button(card, text='Apply', command=self.on_theme_change) 
        self.apply_theme_button.grid(row=1, column=2, sticky='e') 
        self.profile_name_label = ttk.Label(card, text='Profile name') 
        self.profile_name_label.grid(row=2, column=0, sticky='w', pady=(12, 0)) 
        ttk.Entry(card, textvariable=self.profile_name_var).grid(row=2, column=1, sticky='we', padx=(8, 8), pady=(12, 0)) 
        self.save_profile_button = ttk.Button(card, text='Save profile', command=self.save_profile) 
        self.save_profile_button.grid(row=2, column=2, sticky='e', pady=(12, 0)) 
        self.load_profile_button = ttk.Button(card, text='Load profile', command=self.load_profile) 
        self.load_profile_button.grid(row=3, column=2, sticky='e', pady=(8, 0)) 
        ttk.Label(card, text='Recent generated files', style='CardTitle.TLabel').grid(row=4, column=0, columnspan=3, sticky='w', pady=(16, 6)) 
        self.history_list = tk.Listbox(card, height=10) 
        self.history_list.grid(row=5, column=0, columnspan=3, sticky='nsew') 
        self.history_list.bind('<<ListboxSelect>>', self.on_history_select) 
        card.grid_columnconfigure(1, weight=1) 
        card.grid_rowconfigure(5, weight=1)

    def choose_logo(self): 
        return 

 
    def _load_logo(self): 
        self.logo_label.configure(text='RESP2', image='') 
        if hasattr(self, 'about_logo_label'): 
            self.about_logo_label.configure(text='RESP2', image='') 

 
    def update_route_preview(self):
        try:
            routes = build_route_line(self.task_var.get(), self.functional_var.get(), self.basis_var.get(), self.extra_var.get(), self.solvent_var.get())
        except Exception as exc:
            route = f'Invalid route: {exc}'
        else:
            route = ' / '.join((routes['opt'], routes['gas'], routes['solv']))
        self.route_preview_var.set(route)

    def update_batch_preview(self):
        cmd = (
            f"RESP2_cli_v100.exe --batch --smiles '{self.smiles_var.get().strip()}' " +
            f"--filename '{self.filename_var.get().strip()}' --title '{self.title_var.get().strip()}' --outdir '{self.outdir_var.get().strip()}' " +
            f"--nproc '{self.nproc_var.get().strip()}' --mem '{self.mem_var.get().strip()}' " +
            f"--opt-basis '{self.task_var.get().strip()}' --functional '{self.functional_var.get().strip()}' " +
            f"--sp-basis '{self.basis_var.get().strip()}' --extra '{self.extra_var.get().strip()}' " +
            f"--charge '{self.charge_var.get().strip()}' --mult '{self.multi_var.get().strip()}' --solvent '{self.solvent_var.get().strip()}'"
        )
        self.batch_preview_var.set(cmd)

    def copy_route_line(self): 
        self.root.clipboard_clear() 
        self.root.clipboard_append(self.route_preview_var.get()) 
        self.info_var.set(self.tr('copy_route')) 
    def copy_batch_command(self): 
        self.update_batch_preview() 
        self.root.clipboard_clear() 
        self.root.clipboard_append(self.batch_preview_var.get()) 
        self.info_var.set(self.tr('copy_cmd')) 
    def _profile_path(self): 
        name = re.sub(r'[^A-Za-z0-9_-]+', '_', self.profile_name_var.get().strip() or 'default') 
        path = app_base_dir() / 'profiles' 
        path.mkdir(parents=True, exist_ok=True) 
        return path / f'{name}.json' 
    def _collect_profile(self): 
        return {'nproc': self.nproc_var.get(), 'mem': self.mem_var.get(), 'task': self.task_var.get(), 'functional': self.functional_var.get(), 'basis': self.basis_var.get(), 'extra': self.extra_var.get(), 'charge': self.charge_var.get(), 'mult': self.multi_var.get(), 'solvent': self.solvent_var.get()} 
    def save_profile(self): 
        import json 
        self._profile_path().write_text(json.dumps(self._collect_profile(), ensure_ascii=False, indent=2), encoding='utf-8') 
        self.info_var.set(self.tr('profile_ok')) 
    def load_profile(self): 
        import json 
        p = self._profile_path() 
        if not p.exists(): 
            self.info_var.set('Profile not found') 
            return 
        data = json.loads(p.read_text(encoding='utf-8')) 
        self.nproc_var.set(str(data.get('nproc', self.nproc_var.get()))) 
        self.mem_var.set(str(data.get('mem', self.mem_var.get()))) 
        self.task_var.set(str(data.get('task', self.task_var.get()))) 
        self.functional_var.set(str(data.get('functional', self.functional_var.get()))) 
        self.basis_var.set(str(data.get('basis', self.basis_var.get()))) 
        self.extra_var.set(str(data.get('extra', self.extra_var.get()))) 
        self.charge_var.set(str(data.get('charge', self.charge_var.get()))) 
        self.multi_var.set(str(data.get('mult', self.multi_var.get()))) 
        self.solvent_var.set(str(data.get('solvent', self.solvent_var.get()))) 
        self.on_solvent_change() 
        self.info_var.set(self.tr('profile_ok')) 
 
    def _recent_history_path(self): 
        return app_base_dir() / 'recent_history.json' 
 
    def _load_recent_history(self): 
        self.recent_history = [] 
        p = self._recent_history_path() 
        if p.exists(): 
            try: 
                data = json.loads(p.read_text(encoding='utf-8')) 
                if isinstance(data, list): 
                    self.recent_history = data 
            except Exception: 
                self.recent_history = [] 
        self._refresh_history_list() 
 
    def _save_recent_history(self): 
        try: 
            self._recent_history_path().write_text(json.dumps(self.recent_history, ensure_ascii=False, indent=2), encoding='utf-8') 
        except Exception: 
            pass 
 
    def _refresh_history_list(self): 
        if not hasattr(self, 'history_list'): 
            return 
        self.history_list.delete(0, 'end') 
        for item in self.recent_history[:30]: 
            name = pathlib.Path(item.get('path', '')).name 
            stamp = item.get('time', '') 
            self.history_list.insert('end', f'{stamp} - {name}') 
 
    def _append_history(self, out_path, smiles_text): 
        out_path = str(out_path) 
        entry = {'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'path': out_path, 'smiles': smiles_text} 
        self.recent_history = [x for x in self.recent_history if x.get('path') != out_path] 
        self.recent_history.insert(0, entry) 
        self.recent_history = self.recent_history[:30] 
        self._save_recent_history() 
        self._refresh_history_list() 
 
    def on_history_select(self, _event=None): 
        if not hasattr(self, 'history_list'): 
            return 
        sel = self.history_list.curselection() 
        if not sel: 
            return 
        idx = int(sel[0]) 
        try: 
            item = self.recent_history[idx] 
        except Exception: 
            return 
        p = pathlib.Path(item.get('path', '')) 
        if p.name: 
            self.filename_var.set(p.stem) 
            self.outdir_var.set(str(p.parent)) 
        if item.get('smiles', ''): 
            self.smiles_var.set(item.get('smiles', '')) 
        self.update_batch_preview() 
        self.info_var.set(f'Loaded history item: {p.name}') 
 
    def _set_result_preview(self, text): 
        if not hasattr(self, 'result_preview_box'): 
            return 
        self.result_preview_box.configure(state='normal') 
        self.result_preview_box.delete('1.0', 'end') 
        self.result_preview_box.insert('1.0', text) 
        self.result_preview_box.configure(state='disabled') 

    def _build_preview_text(self): 
        raw = self.smiles_var.get().strip() 
        if not raw: 
            raise ValueError('SMILES is empty') 
        canonical = canonicalize_smiles(raw) 
        name_map = load_name_map(pathlib.Path(self.names_file)) 
        suggested_name, _ = suggest_name(canonical, name_map) 
        base_name = sanitize_name(self.filename_var.get().strip()) if self.filename_var.get().strip() else suggested_name
        title_text = self.title_var.get().strip() if self.title_var.get().strip() else base_name 
        nproc_v = int(str(self.nproc_var.get()).strip()) 
        if nproc_v < 1: 
            raise ValueError('nprocshared must be positive') 
        mem_v = str(self.mem_var.get()).strip() 
        if not mem_v: 
            raise ValueError('memory cannot be empty') 
        charge_v = int(str(self.charge_var.get()).strip()) 
        multi_v = int(str(self.multi_var.get()).strip()) 
        route_lines = build_route_line(self.task_var.get(), self.functional_var.get(), self.basis_var.get(), self.extra_var.get(), self.solvent_var.get()) 
        coords = format_coordinates(generate_3d_mol(canonical)) 
        text = build_gjf_text(title_text, coords, nproc_v, mem_v, route_lines, charge_v, multi_v) 
        return text, canonical, base_name 

    def preview_gjf(self): 
        try: 
            text, canonical, base_name = self._build_preview_text() 
            self._set_result_preview(text) 
            self.preview_status_var.set(f'Preview ready: {base_name}.gjf ; {canonical}') 
            self.info_var.set('Preview updated.') 
            self.log(f'Preview ready: {base_name}.gjf') 
        except Exception as exc: 
            messagebox.showerror('Preview failed', str(exc)) 
            self.preview_status_var.set(f'Preview failed: {exc}') 

    def copy_result_preview(self): 
        if not hasattr(self, 'result_preview_box'): 
            return 
        text = self.result_preview_box.get('1.0', 'end').strip() 
        if not text: 
            self.info_var.set('Preview is empty.') 
            return 
        self.root.clipboard_clear() 
        self.root.clipboard_append(text) 
        self.info_var.set('Preview copied.') 

    def _build_batch_tab(self): 
        card = ttk.Frame(self.batch_tab, style='Card.TFrame', padding=14) 
        card.pack(fill='both', expand=True, pady=(8, 0), padx=8) 
        ttk.Label(card, text='Batch Task Center', style='CardTitle.TLabel').grid(row=0, column=0, columnspan=4, sticky='w') 
        ttk.Label(card, text='Input format: SMILES[,filename] one per line. Lines starting with # are ignored.').grid(row=1, column=0, columnspan=4, sticky='w', pady=(6, 6)) 
        ttk.Label(card, text='Output directory').grid(row=2, column=0, sticky='w') 
        ttk.Entry(card, textvariable=self.batch_outdir_var).grid(row=2, column=1, columnspan=2, sticky='we', padx=(8, 8)) 
        ttk.Button(card, text='Browse', command=self.choose_batch_outdir, style='Secondary.TButton').grid(row=2, column=3, sticky='e') 
        toolbar = ttk.Frame(card, style='Card.TFrame') 
        toolbar.grid(row=3, column=0, columnspan=4, sticky='we', pady=(8, 6)) 
        ttk.Button(toolbar, text='Load file', command=self.load_batch_file, style='Secondary.TButton').pack(side='left') 
        ttk.Button(toolbar, text='Run batch', command=self.run_batch_jobs, style='Primary.TButton').pack(side='left', padx=(8, 0)) 
        self.batch_progress = ttk.Progressbar(toolbar, mode='determinate', length=240) 
        self.batch_progress.pack(side='left', padx=(14, 8)) 
        ttk.Label(toolbar, textvariable=self.batch_status_var, style='Hint.TLabel').pack(side='left') 
        self.batch_input_box = scrolledtext.ScrolledText(card, height=10, font=('Consolas', 10)) 
        self.batch_input_box.grid(row=4, column=0, columnspan=4, sticky='nsew') 
        self.batch_input_box.insert('1.0', 'O=C1OCC(F)O1,FEC\nCOC(=O)OC,DMC\n# SMILES,filename') 
        self.batch_tree = ttk.Treeview(card, columns=('idx', 'smiles', 'name', 'status', 'output'), show='headings', height=9) 
        self.batch_tree.grid(row=5, column=0, columnspan=4, sticky='nsew', pady=(8, 0)) 
        self.batch_tree.heading('idx', text='#') 
        self.batch_tree.heading('smiles', text='SMILES') 
        self.batch_tree.heading('name', text='File name') 
        self.batch_tree.heading('status', text='Status') 
        self.batch_tree.heading('output', text='Output or error') 
        self.batch_tree.column('idx', width=40, anchor='center') 
        self.batch_tree.column('smiles', width=250) 
        self.batch_tree.column('name', width=140) 
        self.batch_tree.column('status', width=80, anchor='center') 
        self.batch_tree.column('output', width=360) 
        self.batch_log_box = scrolledtext.ScrolledText(card, height=7, font=('Consolas', 9)) 
        self.batch_log_box.grid(row=6, column=0, columnspan=4, sticky='nsew', pady=(8, 0)) 
        card.grid_columnconfigure(1, weight=1) 
        card.grid_rowconfigure(4, weight=1) 
        card.grid_rowconfigure(5, weight=1) 
        card.grid_rowconfigure(6, weight=1) 

    def choose_batch_outdir(self): 
        selected = filedialog.askdirectory(title='Select batch output directory') 
        if selected: 
            self.batch_outdir_var.set(selected) 

    def load_batch_file(self): 
        path = filedialog.askopenfilename(title='Select batch input file', filetypes=[('Text and CSV', '*.txt *.csv'), ('All files', '*.*')]) 
        if not path: 
            return 
        data = pathlib.Path(path).read_text(encoding='utf-8') 
        self.batch_input_box.delete('1.0', 'end') 
        self.batch_input_box.insert('1.0', data) 
        self.batch_status_var.set('Batch file loaded.') 

    def _parse_batch_jobs(self): 
        jobs = [] 
        for raw in self.batch_input_box.get('1.0', 'end').splitlines(): 
            line = raw.strip() 
            if (not line) or line.startswith('#'): 
                continue 
            if ',' in line: 
                parts = [x.strip() for x in line.split(',', 1)] 
            elif '	' in line: 
                parts = [x.strip() for x in line.split('	', 1)] 
            else: 
                parts = [line, ''] 
            smiles_text = parts[0].strip() 
            name_text = parts[1].strip() if len(parts) == 2 else '' 
            if smiles_text: 
                jobs.append((smiles_text, name_text)) 
        return jobs 

    def run_batch_jobs(self): 
        jobs = self._parse_batch_jobs() 
        if not jobs: 
            messagebox.showerror('Batch failed', 'No valid batch lines were found.') 
            return 
        outdir = self.batch_outdir_var.get().strip() or self.outdir_var.get().strip() 
        self.batch_tree.delete(*self.batch_tree.get_children()) 
        self.batch_log_box.delete('1.0', 'end') 
        total = len(jobs) 
        ok_count = 0 
        fail_count = 0 
        self.batch_progress.configure(maximum=total, value=0) 
        for idx, pair in enumerate(jobs, 1): 
            smiles_text, file_name = pair 
            try: 
                out, mol_name, canonical, title_text = generate_gjf_file(smiles_text, outdir, self.names_file, file_name, file_name, self.nproc_var.get(), self.mem_var.get(), self.task_var.get(), self.functional_var.get(), self.basis_var.get(), self.extra_var.get(), self.charge_var.get(), self.multi_var.get(), self.solvent_var.get()) 
                ok_count += 1 
                status = 'OK' 
                output_text = str(out) 
                self._append_history(out, smiles_text) 
                log_line = f'[OK] {idx}/{total} {smiles_text} : {output_text} ; {mol_name} ; {canonical}' 
            except Exception as exc: 
                fail_count += 1 
                status = 'FAIL' 
                output_text = str(exc) 
                log_line = f'[FAIL] {idx}/{total} {smiles_text} : {output_text}' 
            self.batch_tree.insert('', 'end', values=(idx, smiles_text[:42], file_name or '-', status, output_text)) 
            self.batch_log_box.insert('end', log_line + chr(10)) 
            self.batch_log_box.see('end') 
            self.batch_progress.configure(value=idx) 
            self.batch_status_var.set(f'Running {idx}/{total} ...') 
            self.root.update_idletasks() 
        self.batch_status_var.set(f'Done. Total={total}, OK={ok_count}, FAIL={fail_count}') 
        self.info_var.set(self.batch_status_var.get()) 
    def log(self, text):  
        self.log_box.insert('end', text + chr(10))  
        self.log_box.see('end')  
  
 
    def choose_outdir(self): 
        selected = filedialog.askdirectory(title='Select output directory') 
        if selected: 
            self.outdir_var.set(selected)

    def sync_title_from_filename(self):
        value = self.filename_var.get().strip()
        if not value:
            value = 'RESP2 job'
        self.title_var.set(value)
        self.update_batch_preview()
        self.info_var.set(f'Title set to: {value}')

    def choose_chk_dir(self):
        self.sync_title_from_filename()
    def on_solvent_change(self, *args): 
        self.update_solvent_hint() 
        self.update_route_preview() 
        self.update_batch_preview() 

    def update_solvent_hint(self):  
        keyword = parse_solvent_keyword(self.solvent_var.get())  
        eps = solvent_epsilon_text(self.solvent_var.get())  
        if keyword.lower() == 'none':  
            self.solvent_hint_var.set('RESP2 requires a solvent for the second link1 step.')  
        elif eps == '-':  
            self.solvent_hint_var.set(f'RESP2 solvent step: {keyword} (custom epsilon).')  
        else:  
            self.solvent_hint_var.set(f'RESP2 solvent step: {keyword}, epsilon={eps}.')  
  
    def show_solvent_table(self):  
        win = tk.Toplevel(self.root)  
        win.title('Gaussian solvents and dielectric constants')  
        win.geometry('520x520')  
        frame = ttk.Frame(win, padding=10)  
        frame.pack(fill='both', expand=True)  
        ttk.Label(frame, text='Solvent keyword and dielectric constant').pack(anchor='w')  
        tree = ttk.Treeview(frame, columns=('k', 'e'), show='headings', height=20)  
        tree.heading('k', text='Keyword')  
        tree.heading('e', text='Epsilon')  
        tree.column('k', width=300)  
        tree.column('e', width=120, anchor='center')  
        tree.pack(fill='both', expand=True, pady=(6, 0))  
        for k, e in SOLVENT_DATA:  
            tree.insert('', 'end', values=(k, e))  
  
    def analyze_smiles(self):  
        try:  
            raw = self.smiles_var.get().strip()  
            if not raw:  
                raise ValueError('SMILES is empty')  
            canonical = canonicalize_smiles(raw)  
            name_map = load_name_map(self.names_file)  
            suggested, mol_name = suggest_name(canonical, name_map)  
            self.filename_var.set(suggested)  
            self.info_var.set(f'Canonical: {canonical}; Name: {suggested}; Molecule: {mol_name}')  
            self.log(f'Analyze success: {raw} - ({mol_name})')  
        except Exception as exc:  
            messagebox.showerror('Analyze failed', str(exc))  
            self.log(f'Analyze failed: {exc}')  
  
    def generate_gjf(self):
        try:
            out, mol_name, canonical, title_text = generate_gjf_file(
                self.smiles_var.get(), self.outdir_var.get(), self.names_file,
                self.filename_var.get(), self.title_var.get(), self.nproc_var.get(), self.mem_var.get(),
                self.task_var.get(), self.functional_var.get(), self.basis_var.get(),
                self.extra_var.get(), self.charge_var.get(), self.multi_var.get(),
                self.solvent_var.get()
            )
            self.filename_var.set(pathlib.Path(out).stem)
            self.title_var.set(title_text)
            self.info_var.set(f'Generated: {out}')
            self.log(f'Generated GJF: {out}; {mol_name}; {canonical}')
            self._append_history(out, self.smiles_var.get().strip())
            try:
                preview_text = pathlib.Path(out).read_text(encoding='utf-8')
                self._set_result_preview(preview_text)
                self.preview_status_var.set(f'Loaded generated file: {pathlib.Path(out).name}')
            except Exception:
                pass
            messagebox.showinfo('Success', f'GJF generated:\n{out}')
        except Exception as exc:
            messagebox.showerror('Generate failed', str(exc))
            self.log(f'Generate failed: {exc}')

def run_gui():  
    root = tk.Tk()  
    app = SmilesToGjfApp(root)  
    app.log('Ready.')  
    root.mainloop()  
  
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
        out, mol_name, canonical, title_text = generate_gjf_file(args.smiles, args.outdir, names_path, args.filename, args.title, args.nproc, args.mem, args.opt_basis, args.functional, args.sp_basis, args.extra, args.charge, args.mult, args.solvent)
        print(f'Output: {out}')
        print(f'Molecule: {mol_name}')
        print(f'Canonical: {canonical}')
        print(f'Title: {title_text}')
    else:
        run_gui()

if __name__ == '__main__':
    main()
