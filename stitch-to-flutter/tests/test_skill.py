import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from analyze_stitch import analyze, load_export
from audit_flutter_theme import scan, compare, literal_color


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stitch tests '); self.addCleanup(self.temp.cleanup); self.tmp=Path(self.temp.name)
        self.fixture=ROOT/'examples/fixture export'; self.actual=ROOT/'examples/actual.png'; self.out=self.tmp/'output with spaces'
    def cli(self,name,*args,expected=0):
        p=subprocess.run([sys.executable,str(ROOT/'scripts'/name),*map(str,args)],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,expected,p.stdout+'\n'+p.stderr); return p
    def badzip(self,name,entries):
        p=self.tmp/name
        with zipfile.ZipFile(p,'w') as z:
            for k,v in entries: z.writestr(k,v)
        return p
    def test_directory(self):
        d=analyze(self.fixture); self.assertEqual(d['screenshot']['width'],360); self.assertIn('button',d['inventory'])
    def test_zip_matches_directory(self):
        a=analyze(self.fixture); b=analyze(ROOT/'examples/fixture export.zip'); self.assertEqual(a['files'],b['files']); self.assertEqual(a['tokens'],b['tokens'])
    def test_component_hierarchy(self):
        nodes=analyze(self.fixture)['elements']; button=next(n for n in nodes if n['tag']=='button'); self.assertEqual(button['text_excerpt'],'Example'); self.assertEqual(nodes[button['parent_id']-1]['tag'],'div')
    def test_case_insensitive_archive_parent_collision(self):
        with self.assertRaises(ValueError): load_export(self.badzip('collision.zip',[('A',b'x'),('a/other',b'y')]))
    def test_dynamic_config_not_executed(self):
        d=self.tmp/'export'; shutil.copytree(self.fixture,d); (d/'code.html').write_text('<script>tailwind.config = {theme: getTheme()};</script><p class="text-sm rounded-lg">hello</p>'); a=analyze(d); self.assertTrue(any('Tailwind config not supported' in x['reason'] for x in a['unresolved'])); self.assertTrue(any(t['property']=='font-size' and t['status']=='inferred' for t in a['tokens']))
    def test_invalid_zip(self):
        p=self.tmp/'invalid.zip'; p.write_bytes(b'bad archive'); self.cli('analyze_stitch.py','--input',p,'--output-dir',self.out,expected=1)
    def test_unsafe_zip_paths(self):
        for name in ('../bad','/absolute','C:/bad','a\\bad','a/../bad','CON.txt','a//bad'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError): load_export(self.badzip('bad.zip',[(name,b'x')]))
    def test_zip_symlink(self):
        p=self.tmp/'link.zip'; i=zipfile.ZipInfo('link'); i.create_system=3; i.external_attr=0o120777<<16
        with zipfile.ZipFile(p,'w') as z: z.writestr(i,'../outside')
        with self.assertRaises(ValueError): load_export(p)
    def test_duplicate_zip_entries(self):
        with self.assertRaises(ValueError): load_export(self.badzip('dup.zip',[('code.html',b'a'),('CODE.HTML',b'b')]))
    def test_multiple_revisions(self):
        with self.assertRaises(ValueError): load_export(self.badzip('multi.zip',[(f'{r}/{p.name}',p.read_bytes()) for r in ('old','new') for p in self.fixture.iterdir()]))
    def test_missing_export(self):
        (self.tmp/'code.html').write_text(''); self.cli('analyze_stitch.py','--input',self.tmp,'--output-dir',self.out,expected=1)
    def test_css_variables_inline(self):
        ts=analyze(self.fixture)['tokens']; self.assertTrue(any(t['property']=='--primary' and t['value']=='#11243A' for t in ts)); self.assertTrue(any(t['property']=='background-color' and 'inline' in t['context'] and t['value']=='#ffffff' for t in ts))
    def test_arbitrary_and_responsive(self):
        d=analyze(self.fixture); self.assertTrue(any(t['property']=='border-radius' and t['value']=='12px' and 'rounded-[' in t['context'] for t in d['tokens'])); self.assertTrue(any(t['property']=='font-size' and 'text-[16px]' in t['context'] for t in d['tokens'])); self.assertTrue(any(t['conditions']==['md'] for t in d['tokens']))
    def test_design_conflict(self):
        d=analyze(self.fixture); self.assertTrue(any(c['key']=='primary' and set(c['values'])=={'#11243AFF','#224466FF'} for c in d['conflicts']))
    def test_unresolved_css(self):
        ts=analyze(self.fixture)['tokens']; self.assertTrue(any('calc(' in t['value'] and t['status']=='unresolved' for t in ts)); self.assertTrue(any('var(' in t['value'] and t['status']=='unresolved' for t in ts))
    def test_theme_exact_alias_conflict(self):
        es,*_=scan(ROOT/'examples/fixture theme',[]); ts=analyze(self.fixture)['tokens']; cs=compare(ts,es); labels={c['classification'] for c in cs}; self.assertTrue({'Exact match','Existing alias','Conflicting token','Unresolved dynamic value','Potential equivalent'}<=labels); self.assertTrue(any(e['name']=='aliasColor' and e['status']=='alias' and e['normalized_color']=='#11243AFF' for e in es))
    def test_color_formats(self):
        self.assertEqual(literal_color('Color.fromARGB(255, 17, 36, 58)'),'#11243AFF'); self.assertEqual(literal_color('Color.fromRGBO(17, 36, 58, 0.5)'),'#11243A80'); self.assertIsNone(literal_color('Color.fromRGBO(17, 36, 58, 2)'))
    def test_theme_missing(self):
        es,*_=scan(ROOT/'examples/fixture theme',[]); t={'id':1,'property':'color','value':'#010203','normalized_color':'#010203FF','status':'extracted','category':'color'}; self.assertEqual(compare([t],es)[0]['classification'],'Missing token')
    def test_paths_spaces_cli(self):
        self.cli('analyze_stitch.py','--input',self.fixture,'--output-dir',self.out); self.cli('audit_flutter_theme.py','--theme-dir',ROOT/'examples/fixture theme','--stitch-analysis',self.out/'stitch-analysis.json','--output-dir',self.out); self.assertTrue((self.out/'flutter-theme-audit.md').is_file())
    def test_mismatch_side_by_side(self):
        self.cli('compare_screens.py','--reference',self.fixture/'screen.png','--actual',self.actual,'--output-dir',self.out); d=json.loads((self.out/'visual-comparison.json').read_text()); self.assertFalse(d['original_dimensions_equal']); self.assertEqual(d['reference']['scale'],1); self.assertEqual(d['genuine_visual_inspection'],'NOT VERIFIED'); self.assertEqual(d['acceptance'],'NOT ASSESSED');
        with Image.open(self.out/'comparison.png') as im: self.assertEqual(im.size,(786,776)); im.verify()
    def test_difference_size_mismatch(self):
        self.cli('compare_screens.py','--reference',self.fixture/'screen.png','--actual',self.actual,'--output-dir',self.out,'--difference',expected=1)
    def test_explicit_crop_difference(self):
        self.cli('compare_screens.py','--reference',self.fixture/'screen.png','--actual',self.actual,'--output-dir',self.out,'--actual-crop','0,0,360,640','--difference'); d=json.loads((self.out/'visual-comparison.json').read_text()); self.assertEqual(d['actual']['crop_ltrb'],[0,0,360,640]); self.assertTrue((self.out/'difference.png').is_file())
    def test_invalid_png(self):
        p=self.tmp/'bad.png'; p.write_bytes(b'not PNG'); self.cli('compare_screens.py','--reference',p,'--actual',self.actual,'--output-dir',self.out,expected=1)
        d=self.tmp/'export'; shutil.copytree(self.fixture,d); (d/'screen.png').write_bytes(b'broken'); self.cli('analyze_stitch.py','--input',d,'--output-dir',self.out,expected=1)
    def test_bad_schema(self):
        p=self.tmp/'bad.json'; p.write_text('{}'); self.cli('audit_flutter_theme.py','--theme-dir',ROOT/'examples/fixture theme','--stitch-analysis',p,'--output-dir',self.out,expected=1)
    def test_cli_usage(self):
        self.cli('analyze_stitch.py',expected=2)
    def test_validation(self):
        self.cli('validate_skill.py','--structure-only'); self.cli('validate_skill.py','--root',self.tmp,'--structure-only',expected=1)

if __name__=='__main__': unittest.main()
