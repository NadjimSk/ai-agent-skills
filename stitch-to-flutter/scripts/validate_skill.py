"""Validate the installed skill, references, sample JSON and CLI smoke tests."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REQUIRED=['SKILL.md','README.md','requirements.txt','references/stitch-export-analysis.md','references/html-to-flutter.md','references/design-system-parity.md','references/responsive-layout.md','references/application-states.md','references/visual-acceptance.md','references/schema.md','scripts/analyze_stitch.py','scripts/audit_flutter_theme.py','scripts/compare_screens.py','scripts/validate_skill.py','scripts/common.py','tests/test_skill.py','examples/checkpoint.md','examples/literie-royale-profile.json','examples/fixture export/code.html','examples/fixture export/DESIGN.md','examples/fixture export/screen.png','examples/fixture theme/app_colors.dart','examples/actual.png','examples/output/analysis/stitch-analysis.json','examples/output/analysis/stitch-analysis.md','examples/output/analysis/flutter-theme-audit.json','examples/output/analysis/flutter-theme-audit.md','examples/output/comparison/visual-comparison.json','examples/output/comparison/visual-comparison.md','examples/output/comparison/comparison.png']
GATES=['Discovery','Version','Existing implementation','Extraction','Reconciliation','Mapping','Unsupported functionality','Bounded plan','Implementation','Tests','Android capture','Compare','Correct','Evidence']
SCRIPTS=['analyze_stitch.py','audit_flutter_theme.py','compare_screens.py','validate_skill.py']


def validate_json(root):
    for p in sorted(root.rglob('*.json')):
        if any(x in ('.venv','venv','.git','__pycache__','work') for x in p.relative_to(root).parts): continue
        d=json.loads(p.read_text(encoding='utf-8'))
        if p.name not in ('stitch-analysis.json','flutter-theme-audit.json','visual-comparison.json'): continue
        if d.get('schema_version')!='1.0' or d.get('kind')!=p.stem: raise ValueError(f'Bad schema envelope: {p}')
        required={'stitch-analysis':['input','files','screenshot','tokens','conflicts','duplicates','unresolved','breakpoints','assets','inventory','elements','limitations'],'flutter-theme-audit':['theme_dir','stitch_analysis_sha256','sources','entries','references','widgets','comparisons','limitations'],'visual-comparison':['reference','actual','original_dimensions_equal','compared_dimensions_equal','alignment','artifacts','genuine_visual_inspection','acceptance','limitations']}[p.stem]
        if any(k not in d for k in required): raise ValueError(f'Missing schema field: {p}')
        if p.stem=='stitch-analysis':
            for t in d['tokens']:
                if not {'id','property','value','source','line','context','conditions','category','status'}<=t.keys() or t['status'] not in ('extracted','inferred','unresolved'): raise ValueError(f'Invalid token in {p}')
        if p.stem=='visual-comparison' and (d['genuine_visual_inspection']!='NOT VERIFIED' or d['acceptance']!='NOT ASSESSED'): raise ValueError('Example asserts unsupported visual acceptance')


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); parser.add_argument('--structure-only',action='store_true',help='Skip CLI smoke tests (still check dependencies)'); args=parser.parse_args(); root=args.root.resolve(); errors=[]
    for f in REQUIRED:
        if not (root/f).is_file(): errors.append('Missing required file: '+f)
    if not errors:
        try:
            content=(root/'SKILL.md').read_text(encoding='utf-8'); m=re.match(r'\A---\s*\n(.*?)\n---\s*\n',content,re.S)
            if not m: raise ValueError('Missing YAML front matter')
            meta=dict(line.split(':',1) for line in m[1].splitlines() if ':' in line)
            if set(meta)!={'name','description'} or meta['name'].strip()!='stitch-to-flutter' or not 1<=len(meta['description'].strip())<=1024: raise ValueError('Invalid metadata name/description')
            for i,g in enumerate(GATES,1):
                if f'{i}. **{g}:**' not in content: errors.append(f'Missing workflow gate {i}: {g}')
            for heading in ('## Non-negotiable authority','## Start and resume','## Protect application','## Vision and stopping'):
                if heading not in content: errors.append('Missing section: '+heading)
            for p in [root/'SKILL.md',root/'README.md',*sorted((root/'references').glob('*.md'))]:
                for target in re.findall(r'(?<!!)\[[^\]\n]+\]\(([^\s)]+)\)',p.read_text(encoding='utf-8')):
                    if '://' in target or target.startswith('#'): continue
                    path=(p.parent/target.split('#')[0]).resolve()
                    if not path.is_relative_to(root) or not path.exists(): errors.append(f'Invalid internal link {p.name}: {target}')
            validate_json(root)
        except Exception as e: errors.append(str(e))
    if errors:
        for error in errors: print('FAIL: '+error,file=sys.stderr)
        return 1
    missing=[x for x in ('PIL','tinycss2') if importlib.util.find_spec(x) is None]
    if missing: print('Missing dependencies: '+', '.join(missing)+'. Install requirements.txt in a venv.',file=sys.stderr); return 3
    if not args.structure_only:
        try:
            with tempfile.TemporaryDirectory(prefix='skill validation ') as td:
                tmp=Path(td); out=tmp/'analysis'; cmp=tmp/'compare'; py=sys.executable
                cmds=[[py,str(root/'scripts'/s),'--help'] for s in SCRIPTS]
                cmds += [[py,str(root/'scripts/analyze_stitch.py'),'--input',str(root/'examples/fixture export'),'--output-dir',str(out)], [py,str(root/'scripts/audit_flutter_theme.py'),'--theme-dir',str(root/'examples/fixture theme'),'--stitch-analysis',str(out/'stitch-analysis.json'),'--output-dir',str(out)], [py,str(root/'scripts/compare_screens.py'),'--reference',str(root/'examples/fixture export/screen.png'),'--actual',str(root/'examples/actual.png'),'--output-dir',str(cmp)]]
                for cmd in cmds:
                    r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
                    if r.returncode: raise ValueError(f'CLI failed: {Path(cmd[1]).name}: {r.stderr}')
                for p in (out/'stitch-analysis.json',out/'flutter-theme-audit.json',cmp/'visual-comparison.json'):
                    if json.loads(p.read_text(encoding='utf-8'))['schema_version']!='1.0': raise ValueError(f'Invalid generated output: {p}')
                from common import read_png
                read_png(cmp/'comparison.png'); read_png(root/'examples/output/comparison/comparison.png')
        except Exception as e: print('FAIL: '+str(e),file=sys.stderr); return 1
    print('PASS: metadata, workflow, required files, internal links, example JSON, dependencies'+(' (CLI smoke skipped)' if args.structure_only else ', all four CLI help commands and three end-to-end smoke commands.')); return 0

if __name__=='__main__': sys.exit(main())
