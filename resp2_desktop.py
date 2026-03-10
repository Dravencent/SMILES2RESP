import pathlib 
import shutil 
import subprocess 
import sys 
 
from PySide6.QtWidgets import QApplication, QAbstractItemView, QComboBox, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QSplitter, QStackedWidget, QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget, QHeaderView 
 
from resp2_core.generator import SOLVENT_OPTIONS, build_gjf_text, build_route_line, canonicalize_smiles, format_coordinates, generate_3d_mol, generate_gjf_file, load_batch_rows_from_workbook, load_name_map, run_batch_generation, suggest_name 
 
APP_TITLE = 'RESP2 Gaussian GJF Generator v1.3' 
VERSION_TEXT = 'v1.3 software / tag v130' 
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
        self.resize(1480, 900) 
        self.names_file = app_base_dir() / 'common_names.tsv' 
        self.batch_rows = [] 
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
        self.stack.addWidget(self.build_generate_page()) 
        self.stack.addWidget(self.build_batch_page()) 
        self.stack.addWidget(self.placeholder_page('History', 'Session history remains lightweight in v1.3. Recent outputs can be reviewed from the status area and batch result table.')) 
        self.stack.addWidget(self.build_release_page()) 
        self.stack.addWidget(self.build_about_page()) 
        splitter = QSplitter() 
        splitter.addWidget(self.stack) 
        splitter.addWidget(tabs) 
        splitter.setSizes([920, 420]) 
        shell.addWidget(self.nav) 
        shell.addWidget(splitter, 1) 
        self.setCentralWidget(root) 
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex) 
        self.nav.setCurrentRow(0) 
        self.setStyleSheet('QMainWindow{background:#eef4f1;color:#20343a;} QListWidget{background:#102129;color:#e9f6f1;border:none;border-radius:20px;padding:12px;} QListWidget::item{padding:12px 14px;border-radius:14px;} QListWidget::item:selected{background:#74c8b3;color:#0d1f20;} QWidget{font-size:14px;} QLineEdit,QPlainTextEdit,QComboBox,QTableWidget{background:#fbfdfc;border:1px solid #c9ddd8;border-radius:14px;padding:8px;} QPushButton{background:#74c8b3;color:#0d1f20;border:none;border-radius:16px;padding:10px 16px;font-weight:600;} QPushButton:hover{background:#8fd6c3;} QLabel#Hero{font-size:28px;font-weight:700;color:#173139;} QLabel#SectionTitle{font-size:18px;font-weight:700;color:#173139;} QGroupBox{border:1px solid #c9ddd8;border-radius:16px;margin-top:8px;padding:10px 12px;} QGroupBox:title{subcontrol-origin:margin;left:12px;padding:0 4px;}') 
 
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
        self.functional_box.setCurrentText(DEFAULTS['functional']) 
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
        return page 
 
    def build_batch_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        title = QLabel('Batch Lab') 
        title.setObjectName('SectionTitle') 
        intro = QLabel('Import an Excel workbook and generate each row independently. Invalid rows are reported without stopping the rest of the batch.') 
        intro.setWordWrap(True) 
        layout.addWidget(title) 
        layout.addWidget(intro) 
        workbook_box = QGroupBox('Workbook') 
        workbook_layout = QVBoxLayout(workbook_box) 
        file_row = QHBoxLayout() 
        self.batch_file_edit = QLineEdit() 
        self.batch_file_edit.setPlaceholderText('Select an Excel workbook (.xlsx)') 
        file_row.addWidget(self.batch_file_edit) 
        pick_button = QPushButton('Load Excel') 
        pick_button.clicked.connect(self.choose_batch_file) 
        file_row.addWidget(pick_button) 
        preflight_button = QPushButton('Preflight') 
        preflight_button.clicked.connect(self.preflight_batch) 
        file_row.addWidget(preflight_button) 
        workbook_layout.addLayout(file_row) 
        workbook_layout.addWidget(QLabel('Template: first column = SMILES, second column = filename.')) 
        layout.addWidget(workbook_box)
        params_box = QGroupBox('Batch Parameters') 
        params_form = QFormLayout(params_box) 
        self.batch_outdir_edit = QLineEdit(str(app_base_dir())) 
        self.batch_nproc_edit = QLineEdit(DEFAULTS['nproc']) 
        self.batch_mem_edit = QLineEdit(DEFAULTS['mem']) 
        self.batch_charge_edit = QLineEdit(DEFAULTS['charge']) 
        self.batch_mult_edit = QLineEdit(DEFAULTS['mult']) 
        self.batch_opt_basis_box = QComboBox() 
        self.batch_opt_basis_box.addItems(BASIS_OPTIONS) 
        self.batch_opt_basis_box.setCurrentText(DEFAULTS['opt_basis']) 
        self.batch_functional_box = QComboBox() 
        self.batch_functional_box.addItems(FUNCTIONAL_OPTIONS) 
        self.batch_functional_box.setCurrentText(DEFAULTS['functional']) 
        self.batch_sp_basis_box = QComboBox() 
        self.batch_sp_basis_box.addItems(BASIS_OPTIONS) 
        self.batch_sp_basis_box.setCurrentText(DEFAULTS['sp_basis'])
        self.batch_extra_edit = QLineEdit(DEFAULTS['extra']) 
        self.batch_solvent_box = QComboBox() 
        self.batch_solvent_box.addItems(SOLVENT_OPTIONS) 
        self.batch_solvent_box.setCurrentText(DEFAULTS['solvent']) 
        params_form.addRow('Output directory', self.batch_outdir_edit) 
        params_form.addRow('nprocshared', self.batch_nproc_edit) 
        params_form.addRow('Memory', self.batch_mem_edit) 
        params_form.addRow('Charge', self.batch_charge_edit) 
        params_form.addRow('Multiplicity', self.batch_mult_edit) 
        params_form.addRow('Opt basis', self.batch_opt_basis_box) 
        params_form.addRow('Functional', self.batch_functional_box) 
        params_form.addRow('SP basis', self.batch_sp_basis_box) 
        params_form.addRow('Extra keywords', self.batch_extra_edit) 
        params_form.addRow('RESP2 solvent', self.batch_solvent_box) 
        layout.addWidget(params_box) 
        controls = QHBoxLayout() 
        browse_button = QPushButton('Browse Output') 
        browse_button.clicked.connect(self.choose_batch_outdir) 
        controls.addWidget(browse_button)
        run_button = QPushButton('Run Batch') 
        run_button.clicked.connect(self.run_batch_job) 
        controls.addWidget(run_button) 
        layout.addLayout(controls) 
        self.batch_summary = QLabel('No workbook loaded yet.') 
        self.batch_summary.setWordWrap(True) 
        layout.addWidget(self.batch_summary) 
        self.batch_result_table = QTableWidget(0, 5) 
        self.batch_result_table.setHorizontalHeaderLabels(['Row', 'Filename', 'SMILES', 'Status', 'Detail']) 
        self.batch_result_table.setEditTriggers(QAbstractItemView.NoEditTriggers) 
        header = self.batch_result_table.horizontalHeader() 
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents) 
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents) 
        header.setSectionResizeMode(2, QHeaderView.Stretch) 
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents) 
        header.setSectionResizeMode(4, QHeaderView.Stretch) 
        layout.addWidget(self.batch_result_table) 
        return page 
 
    def build_release_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        title = QLabel('Release Mission') 
        title.setObjectName('SectionTitle') 
        intro = QLabel('Package the desktop project as a shareable v1.3 release. This page is intended for maintainers building portable Windows artifacts and zip archives.') 
        intro.setWordWrap(True)
        self.release_folder_label = QLabel('Release folder: not built yet') 
        self.release_zip_label = QLabel('Release zip: not built yet') 
        self.release_log = QPlainTextEdit() 
        self.release_log.setReadOnly(True) 
        button = QPushButton('Build v1.3 Release') 
        button.clicked.connect(self.run_release_build) 
        layout.addWidget(title) 
        layout.addWidget(QLabel(VERSION_TEXT)) 
        layout.addWidget(intro) 
        layout.addWidget(button) 
        layout.addWidget(self.release_folder_label) 
        layout.addWidget(self.release_zip_label) 
        layout.addWidget(self.release_log) 
        return page 
 
    def build_about_page(self): 
        page = QWidget() 
        layout = QVBoxLayout(page) 
        layout.setSpacing(10) 
        title = QLabel('About') 
        title.setObjectName('SectionTitle') 
        intro = QLabel('RESP2 Mission Control turns SMILES input into Gaussian GJF decks with a cleaner desktop workflow for single-job and batch generation.') 
        intro.setWordWrap(True) 
        layout.addWidget(title) 
        layout.addWidget(intro) 
        for header_text, body_text in [('Team', TEAM_NAME), ('Developers', DEVELOPERS), ('Contact', CONTACT_EMAIL), ('Project', PROJECT_HOME), ('Version', VERSION_TEXT)]: 
            box = QGroupBox(header_text) 
            box_layout = QVBoxLayout(box) 
            label = QLabel(body_text) 
            label.setWordWrap(True) 
            box_layout.addWidget(label) 
            layout.addWidget(box) 
        layout.addStretch(1) 
        return page
 
    def choose_outdir(self): 
        selected = QFileDialog.getExistingDirectory(self, 'Select output directory', self.outdir_edit.text()) 
        if selected: 
            self.outdir_edit.setText(selected) 
 
    def choose_batch_file(self): 
        selected, _ = QFileDialog.getOpenFileName(self, 'Select Excel workbook', str(app_base_dir()), 'Excel Workbook (*.xlsx)') 
        if selected: 
            self.batch_file_edit.setText(selected) 
 
    def choose_batch_outdir(self): 
        selected = QFileDialog.getExistingDirectory(self, 'Select batch output directory', self.batch_outdir_edit.text()) 
        if selected: 
            self.batch_outdir_edit.setText(selected) 
 
    def preflight_batch(self): 
        workbook_path = self.batch_file_edit.text().strip() 
        if not workbook_path: 
            raise ValueError('Batch workbook is empty') 
        self.batch_rows = load_batch_rows_from_workbook(workbook_path) 
        missing_smiles = sum(1 for row in self.batch_rows if not row['smiles']) 
        missing_filename = sum(1 for row in self.batch_rows if not row['filename']) 
        self.batch_summary.setText(f'Loaded {len(self.batch_rows)} rows. Missing SMILES: {missing_smiles}. Missing filename: {missing_filename}.') 
        self.batch_result_table.setRowCount(len(self.batch_rows)) 
        for index, row in enumerate(self.batch_rows): 
            self.batch_result_table.setItem(index, 0, QTableWidgetItem(str(row['row_number']))) 
            self.batch_result_table.setItem(index, 1, QTableWidgetItem(row['filename'])) 
            self.batch_result_table.setItem(index, 2, QTableWidgetItem(row['smiles'])) 
            self.batch_result_table.setItem(index, 3, QTableWidgetItem('Ready' if row['smiles'] else 'Missing SMILES')) 
            self.batch_result_table.setItem(index, 4, QTableWidgetItem('Preflight complete'))
        routes = build_route_line(self.batch_opt_basis_box.currentText(), self.batch_functional_box.currentText(), self.batch_sp_basis_box.currentText(), self.batch_extra_edit.text(), self.batch_solvent_box.currentText()) 
        self.route_preview.setPlainText('\n'.join([routes['opt'], '', routes['gas'], '', routes['solv']])) 
 
    def run_batch_job(self): 
        try: 
            if not self.batch_rows: 
                self.preflight_batch() 
            results, summary = run_batch_generation(self.batch_rows, self.batch_outdir_edit.text(), self.names_file, '', self.batch_nproc_edit.text(), self.batch_mem_edit.text(), self.batch_opt_basis_box.currentText(), self.batch_functional_box.currentText(), self.batch_sp_basis_box.currentText(), self.batch_extra_edit.text(), self.batch_charge_edit.text(), self.batch_mult_edit.text(), self.batch_solvent_box.currentText()) 
            self.batch_result_table.setRowCount(len(results)) 
            generated_paths = [] 
            for index, row in enumerate(results): 
                self.batch_result_table.setItem(index, 0, QTableWidgetItem(str(row['row_number']))) 
                self.batch_result_table.setItem(index, 1, QTableWidgetItem(row['filename'])) 
                self.batch_result_table.setItem(index, 2, QTableWidgetItem(row['smiles'])) 
                self.batch_result_table.setItem(index, 3, QTableWidgetItem(row['status'])) 
                detail = row['output_path'] if row['status'] == 'generated' else row['error'] 
                self.batch_result_table.setItem(index, 4, QTableWidgetItem(detail)) 
                if row['status'] == 'generated': 
                    generated_paths.append(row['output_path']) 
            self.batch_summary.setText("Batch finished. Success: {summary['success_count']}  Failure: {summary['failure_count']}  Total: {summary['total_count']}") 
            if generated_paths: 
                latest_text = pathlib.Path(generated_paths[-1]).read_text(encoding='utf-8') 
                self.gjf_preview.setPlainText(latest_text) 
                self.status_label.setText("Batch completed with {summary['success_count']} success and {summary['failure_count']} failure entries.") 
        except Exception as exc: 
            QMessageBox.critical(self, 'Batch failed', str(exc))
 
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
        build_script = app_base_dir() / 'build_release.py' 
        if not build_script.exists(): 
            self.release_log.setPlainText('Release builds are available from the source checkout only.') 
            return 
        command = [sys.executable, str(build_script), '--tag', 'v130'] 
        if getattr(sys, 'frozen', False): 
            python_bin = shutil.which('python') or shutil.which('py') 
            if not python_bin: 
                self.release_log.setPlainText('No external Python interpreter was found for running build_release.py from the packaged app.') 
                return 
            command = [python_bin, str(build_script), '--tag', 'v130'] 
        result = subprocess.run(command, cwd=str(app_base_dir()), capture_output=True, text=True) 
        combined = (result.stdout + '\n' + result.stderr).strip() 
        self.release_log.setPlainText(combined) 
        for line in result.stdout.splitlines(): 
            if line.startswith('Release folder:'): 
                self.release_folder_label.setText(line) 
            if line.startswith('Release zip:'): 
                self.release_zip_label.setText(line) 
 
def run_gui(): 
    app = QApplication.instance() or QApplication(sys.argv) 
    window = MissionControlWindow() 
    window.show() 
    app.exec()
