import sys 
import pytest 
sys.path.insert(0, r'D:\Doctor\Code\RESP2\.worktrees\codex-v120-mission-control') 
from resp2_core.generator import build_gjf_text 
from resp2_core.generator import build_route_line 
 
def test_build_route_line_uses_expected_resp2_sections(): 
    routes = build_route_line('TZVP', 'B3LYP', 'def2TZVP', 'em=GD3BJ', 'Ethanol') 
    assert routes['opt'] == '# B3LYP/TZVP em=GD3BJ opt' 
    assert routes['gas'] == '# B3LYP/def2TZVP em=GD3BJ geom=allcheck' 
    assert routes['solv'] == '# B3LYP/def2TZVP em=GD3BJ scrf=solvent=ethanol geom=allcheck' 
 
def test_build_gjf_text_uses_single_percent_gaussian_directives(): 
    pct = chr(37) 
    routes = {'opt': '# opt', 'gas': '# gas', 'solv': '# solv'} 
    text = build_gjf_text('demo', 'C 0.0 0.0 0.0', 96, '384GB', routes, 0, 1) 
    assert f'{pct}nprocshared=96' in text 
    assert f'{pct}mem=384GB' in text 
    assert f'{pct}chk=opt.chk' in text 
    assert f'{pct}oldchk=opt.chk' in text 
    assert f'{pct}{pct}nprocshared' not in text 
    assert f'{pct}{pct}oldchk' not in text 
 
def test_build_gjf_text_preserves_two_blank_lines_before_second_link1_and_at_eof(): 
    routes = {'opt': '# opt', 'gas': '# gas', 'solv': '# solv'} 
    text = build_gjf_text('demo', 'C 0.0 0.0 0.0', 96, '384GB', routes, 0, 1) 
    assert '# gas\n\n\n--link1--' in text 
    assert text.endswith('\n\n\n') 
 
def test_build_route_line_rejects_none_solvent_for_resp2(): 
    with pytest.raises(ValueError): 
        build_route_line('TZVP', 'B3LYP', 'def2TZVP', 'em=GD3BJ', 'None')
