import pathlib 
import subprocess 
import sys 
 
 
def test_batch_cli_uses_shared_core_and_preserves_eof_blank_lines(tmp_path): 
    script = pathlib.Path(__file__).resolve().parents[1] / 'resp2_gui.py' 
    result = subprocess.run([sys.executable, str(script), '--batch', '--smiles', 'CCO', '--filename', 'ethanol_cli', '--title', 'Ethanol_cli', '--outdir', str(tmp_path)], capture_output=True, text=True) 
    assert result.returncode == 0, result.stderr 
    output_path = tmp_path / 'ethanol_cli.gjf' 
    assert output_path.exists() 
    assert output_path.read_text(encoding='utf-8').endswith('\n\n\n')
