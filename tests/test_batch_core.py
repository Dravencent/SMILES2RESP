import sys 
import openpyxl 
sys.path.insert(0, r'D:\Doctor\Code\RESP2\.worktrees\codex-v120-mission-control') 
from resp2_core import generator 
 
def _build_workbook(path, rows): 
    workbook = openpyxl.Workbook() 
    sheet = workbook.active 
    for row in rows: 
        sheet.append(row) 
    workbook.save(path) 
 
def test_load_batch_rows_reads_first_two_columns_and_skips_blank_rows(tmp_path): 
    workbook_path = tmp_path / 'batch.xlsx' 
    _build_workbook(workbook_path, [['smiles', 'filename'], ['O=C1OCC(F)O1', 'FEC'], ['CCO', 'ethanol'], [None, None]]) 
    rows = generator.load_batch_rows_from_workbook(workbook_path) 
    assert rows == [ 
        {'row_number': 2, 'smiles': 'O=C1OCC(F)O1', 'filename': 'FEC'}, 
        {'row_number': 3, 'smiles': 'CCO', 'filename': 'ethanol'}, 
    ] 
 
def test_run_batch_generation_continues_after_invalid_smiles(tmp_path): 
    rows = [ 
        {'row_number': 2, 'smiles': 'not-a-smiles', 'filename': 'bad_row'}, 
        {'row_number': 3, 'smiles': 'CCO', 'filename': 'ethanol_ok'}, 
    ] 
    results, summary = generator.run_batch_generation(rows, tmp_path, tmp_path / 'common_names.tsv', '', '96', '384GB', 'TZVP', 'B3LYP', 'def2TZVP', 'em=GD3BJ', '0', '1', 'Ethanol') 
    assert summary['success_count'] == int('1') 
    assert summary['failure_count'] == int('1') 
    assert results[0]['status'] == 'failed' 
    assert results[1]['status'] == 'generated' 
    assert (tmp_path / 'ethanol_ok.gjf').exists()
