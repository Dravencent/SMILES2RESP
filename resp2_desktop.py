import pathlib 
import subprocess 
import sys 
 
from PySide6.QtWidgets import QApplication, QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QSplitter, QStackedWidget, QTabWidget, QVBoxLayout, QWidget 
 
from resp2_core.generator import SOLVENT_OPTIONS, build_gjf_text, build_route_line, canonicalize_smiles, format_coordinates, generate_3d_mol, generate_gjf_file, load_name_map, suggest_name 
 
APP_TITLE = 'RESP2 Gaussian GJF Generator v1.2' 
VERSION_TEXT = 'v1.2 software / tag v120' 
TEAM_NAME = 'BIT Advanced Energy Materials and Smart Battery Innovation Team' 
DEVELOPERS = 'Zhan Yu, Chen Nan, Chen Renjie' 
CONTACT_EMAIL = '632275830@qq.com' 
PROJECT_HOME = 'https://github.com/Dravencent/RESP2' 
DEFAULTS = {'nproc': '96', 'mem': '384GB', 'opt_basis': 'TZVP', 'functional': 'B3LYP', 'sp_basis': 'def2TZVP', 'extra': 'em=GD3BJ', 'charge': '0', 'mult': '1', 'solvent': 'Ethanol (eps=24.852)'} 
FUNCTIONAL_OPTIONS = ['B3LYP', 'M06-2X', 'wB97XD', 'PBE0', 'BLYP', 'BP86', 'TPSSh', 'HF', 'MP2'] 
BASIS_OPTIONS = ['TZVP', '6-31g(d)', '6-31+g(d,p)', '6-311g(d,p)', 'def2svp', 'def2tzvp', 'cc-pvdz', 'cc-pvtz'] 
 
def app_base_dir(): 
    if getattr(sys, 'frozen', False): 
        return pathlib.Path(sys.executable).resolve().parent 
    return pathlib.Path(__file__).resolve().parent
 
class MissionControlWindow(QMainWindow): 
    def __init__(self): 
        super().__init__() 
        self.setWindowTitle(APP_TITLE) 
        self.resize(1400, 860) 
        self.names_file = app_base_dir() / 'common_names.tsv' 
        root = QWidget() 
        shell = QHBoxLayout(root) 
        self.nav = QListWidget() 
        self.nav.addItems(['Generate', 'Batch', 'History', 'Release', 'About']) 
        self.nav.setFixedWidth(180) 
        self.stack = QStackedWidget() 
        self.route_preview = QPlainTextEdit() 
        self.gjf_preview = QPlainTextEdit() 
        self.route_preview.setReadOnly(True) 
        self.gjf_preview.setReadOnly(True) 
        tabs = QTabWidget() 
        tabs.addTab(self.route_preview, 'Route') 
        tabs.addTab(self.gjf_preview, 'GJF Preview') 
        self.build_generate_page() 
        self.stack.addWidget(self.placeholder_page('Batch Center', 'Use the Generate mission to configure defaults, then use CLI batch mode or the next release build to expand queue automation.')) 
        self.stack.addWidget(self.placeholder_page('History', 'This v1.2 shell focuses on a clean generate and preview workflow. History persistence can be layered on top of the shared core next.')) 
        self.stack.addWidget(self.build_release_page()) 
        self.stack.addWidget(self.build_about_page()) 
        splitter = QSplitter() 
        splitter.addWidget(self.stack) 
        splitter.addWidget(tabs) 
        splitter.setSizes([860, 420]) 
        shell.addWidget(self.nav) 
        shell.addWidget(splitter, 1) 
        self.setCentralWidget(root) 
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex) 
        self.nav.setCurrentRow(0) 
        self.setStyleSheet('QMainWindow{background:#eef4f1;color:#20343a;} QListWidget{background:#102129;color:#e9f6f1;border:none;border-radius:20px;padding:12px;} QListWidget::item{padding:12px 14px;border-radius:14px;} QListWidget::item:selected{background:#74c8b3;color:#0d1f20;} QWidget{font-size:14px;} QLineEdit,QPlainTextEdit,QComboBox{background:#fbfdfc;border:1px solid #c9ddd8;border-radius:16px;padding:8px;} QPushButton{background:#74c8b3;color:#0d1f20;border:none;border-radius:16px;padding:10px 16px;font-weight:600;} QPushButton:hover{background:#8fd6c3;} QLabel#Hero{font-size:28px;font-weight:700;color:#173139;} QLabel#SectionTitle{font-size:18px;font-weight:700;color:#173139;}')
 
    def placeholder_page(self, title_text, body_text): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        title = QLabel(title_text) 
        title.setObjectName('SectionTitle') 
        body = QLabel(body_text) 
        body.setWordWrap(True) 
        layout.addWidget(title) 
        layout.addWidget(body) 
        return page 
 
    def build_generate_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        hero = QLabel('Mission Control Dashboard') 
        hero.setObjectName('Hero') 
        self.status_label = QLabel('Queue geometry, inspect the route chain, and ship a clean RESP2 Gaussian deck.') 
        self.status_label.setWordWrap(True) 
        layout.addWidget(hero) 
        layout.addWidget(self.status_label) 
        form = QFormLayout() 
        self.smiles_edit = QLineEdit() 
        self.outdir_edit = QLineEdit(str(app_base_dir())) 
        self.filename_edit = QLineEdit() 
        self.title_edit = QLineEdit('RESP2 job') 
        self.nproc_edit = QLineEdit(DEFAULTS['nproc']) 
        self.mem_edit = QLineEdit(DEFAULTS['mem']) 
        self.charge_edit = QLineEdit(DEFAULTS['charge']) 
        self.mult_edit = QLineEdit(DEFAULTS['mult']) 
        self.opt_basis_box = QComboBox() 
        self.opt_basis_box.addItems(BASIS_OPTIONS) 
        self.opt_basis_box.setCurrentText(DEFAULTS['opt_basis']) 
        self.functional_box = QComboBox() 
        self.functional_box.addItems(FUNCTIONAL_OPTIONS) 
        self.sp_basis_box = QComboBox() 
        self.sp_basis_box.addItems(BASIS_OPTIONS) 
        self.sp_basis_box.setCurrentText(DEFAULTS['sp_basis']) 
        self.extra_edit = QLineEdit(DEFAULTS['extra']) 
        self.solvent_box = QComboBox() 
        self.solvent_box.addItems(SOLVENT_OPTIONS) 
        self.solvent_box.setCurrentText(DEFAULTS['solvent']) 
        for label, widget in [('SMILES', self.smiles_edit), ('Output directory', self.outdir_edit), ('File name', self.filename_edit), ('Title line', self.title_edit), ('nprocshared', self.nproc_edit), ('Memory', self.mem_edit), ('Charge', self.charge_edit), ('Multiplicity', self.mult_edit), ('Opt basis', self.opt_basis_box), ('Functional', self.functional_box), ('SP basis', self.sp_basis_box), ('Extra keywords', self.extra_edit), ('RESP2 solvent', self.solvent_box)]: 
            form.addRow(label, widget) 
        layout.addLayout(form) 
        row = QHBoxLayout() 
        for text, slot in [('Browse', self.choose_outdir), ('Preview Deck', self.preview_gjf), ('Generate GJF', self.generate_gjf)]: 
            button = QPushButton(text) 
            button.clicked.connect(slot) 
            row.addWidget(button) 
        layout.addLayout(row) 
        self.stack.addWidget(page)
 
    def build_release_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        title = QLabel('Release Mission') 
        title.setObjectName('SectionTitle') 
        self.release_log = QPlainTextEdit() 
        self.release_log.setReadOnly(True) 
        button = QPushButton('Build v1.2 Release') 
        button.clicked.connect(self.run_release_build) 
        layout.addWidget(title) 
        layout.addWidget(QLabel(VERSION_TEXT)) 
        layout.addWidget(button) 
        layout.addWidget(self.release_log) 
        return page 
 
    def build_about_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        title = QLabel('About') 
        title.setObjectName('SectionTitle') 
        layout.addWidget(title) 
        for text in [TEAM_NAME, DEVELOPERS, CONTACT_EMAIL, PROJECT_HOME, VERSION_TEXT]: 
            label = QLabel(text) 
            label.setWordWrap(True) 
            layout.addWidget(label) 
        return page 
 
    def choose_outdir(self): 
        selected = QFileDialog.getExistingDirectory(self, 'Select output directory', self.outdir_edit.text()) 
        if selected: 
            self.outdir_edit.setText(selected) 
 
    def build_preview_text(self): 
        raw = self.smiles_edit.text().strip() 
        if not raw: 
            raise ValueError('SMILES is empty') 
        canonical = canonicalize_smiles(raw) 
        suggested_name, _ = suggest_name(canonical, load_name_map(self.names_file)) 
        base_name = self.filename_edit.text().strip() or suggested_name 
        title_text = self.title_edit.text().strip() or base_name 
        routes = build_route_line(self.opt_basis_box.currentText(), self.functional_box.currentText(), self.sp_basis_box.currentText(), self.extra_edit.text(), self.solvent_box.currentText()) 
        deck = build_gjf_text(title_text, format_coordinates(generate_3d_mol(canonical)), int(self.nproc_edit.text()), self.mem_edit.text(), routes, int(self.charge_edit.text()), int(self.mult_edit.text())) 
        route_text = '\n'.join([routes['opt'], '', routes['gas'], '', routes['solv']]) 
        return route_text, deck, canonical, base_name
 
    def preview_gjf(self): 
        try: 
            route_text, deck, canonical, base_name = self.build_preview_text() 
            self.route_preview.setPlainText(route_text) 
            self.gjf_preview.setPlainText(deck) 
            self.status_label.setText(f'Preview ready: {base_name}.gjf ; {canonical}') 
        except Exception as exc: 
            QMessageBox.critical(self, 'Preview failed', str(exc)) 
 
    def generate_gjf(self): 
        try: 
            output_path, molecule_name, canonical, title_text = generate_gjf_file(self.smiles_edit.text(), self.outdir_edit.text(), self.names_file, self.filename_edit.text(), self.title_edit.text(), self.nproc_edit.text(), self.mem_edit.text(), self.opt_basis_box.currentText(), self.functional_box.currentText(), self.sp_basis_box.currentText(), self.extra_edit.text(), self.charge_edit.text(), self.mult_edit.text(), self.solvent_box.currentText()) 
            self.filename_edit.setText(pathlib.Path(output_path).stem) 
            self.title_edit.setText(title_text) 
            self.gjf_preview.setPlainText(pathlib.Path(output_path).read_text(encoding='utf-8')) 
            self.status_label.setText(f'Generated: {output_path} ; {molecule_name} ; {canonical}') 
            QMessageBox.information(self, 'Success', f'GJF generated:\n{output_path}') 
        except Exception as exc: 
            QMessageBox.critical(self, 'Generate failed', str(exc)) 
 
    def run_release_build(self): 
        result = subprocess.run([sys.executable, 'build_release.py', '--tag', 'v120'], cwd=str(app_base_dir()), capture_output=True, text=True) 
        self.release_log.setPlainText(result.stdout + '\n' + result.stderr) 
 
def run_gui(): 
    app = QApplication.instance() or QApplication(sys.argv) 
    window = MissionControlWindow() 
    window.show() 
    app.exec()
