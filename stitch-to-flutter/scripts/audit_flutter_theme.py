"""Read-only static Dart theme inventory and Stitch token reconciliation."""
import argparse
import json
from pathlib import Path
import re
import sys
from collections import defaultdict
from common import output_pair, mdcell, digest


def strip_comments(text):
    # Keep string literals and line numbers. Dart nested block comments are not fully parsed.
    pattern=r'''("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|//[^\n]*|/\*[\s\S]*?\*/'''
    return re.sub(pattern,lambda m:m[0] if m[1] else re.sub(r'[^\n]',' ',m[0]),text)


def literal_color(expr):
    e=expr.strip().removeprefix('const ').strip()
    m=re.fullmatch(r'Color\(\s*0x([0-9a-fA-F]{8})\s*\)',e)
    if m: return ('#'+m[1][2:]+m[1][:2]).upper()
    m=re.fullmatch(r'Color\.from(ARGB|RGBO)\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d*\.?\d+)\s*\)',e)
    if m:
        x,y,z,w=map(float,m.groups()[1:]); vals=[y,z,w,x] if m[1]=='ARGB' else [x,y,z,round(w*255)]
        if all(0<=v<=255 and v.is_integer() if isinstance(v,float) else 0<=v<=255 for v in vals) and (m[1]=='ARGB' or 0<=w<=1): return '#'+''.join(f'{int(v):02X}' for v in vals)
    return None


def scan(theme_dir,widget_dirs):
    if not theme_dir.is_dir(): raise ValueError('Theme directory not found')
    paths=sorted(theme_dir.rglob('*.dart')); entries=[]; references=[]; sources=[]
    if not paths: raise ValueError('No Dart files in theme directory')
    for p in paths:
        if p.is_symlink(): continue
        raw=p.read_bytes(); text=strip_comments(raw.decode('utf-8-sig')); sources.append({'path':str(p),'sha256':digest(raw)})
        # Semicolon-terminated static/final/const declarations, not a Dart parser.
        for m in re.finditer(r'\b(?:static\s+)?(?:const|final)\s+(?:(Color|TextStyle|double|int|num|EdgeInsets(?:Geometry)?|BorderRadius(?:Geometry)?|Radius|ThemeData|ColorScheme|String)\s+)?(\w+)\s*=\s*([^;]+);',text):
            typ,name,expr=m.groups(); expr=expr.strip(); value=literal_color(expr); cat=None
            if value or typ=='Color' or re.search(r'\b(?:Color\s*\(|Color\.|Colors\.)',expr): cat='color'
            elif typ=='TextStyle' or re.match(r'(?:const\s+)?TextStyle\(',expr): cat='typography'
            elif typ in ('ThemeData','ColorScheme'): cat='theme'
            elif typ in ('BorderRadius','BorderRadiusGeometry','Radius') or re.search(r'\b(?:BorderRadius|Radius)\.',expr) or re.search(r'radius|corner',name,re.I): cat='radius'
            elif typ in ('EdgeInsets','EdgeInsetsGeometry') or re.search(r'\bEdgeInsets\.',expr) or re.search(r'spac|padding|margin|gap|inset',name,re.I): cat='spacing'
            elif typ in ('int','double','num') or re.fullmatch(r'[\d.]+',expr): cat='numeric'
            elif typ=='String' and re.search(r'font',name,re.I): cat='typography'
            elif re.fullmatch(r'(?:\w+\.)?\w+',expr): cat='alias_candidate'
            if not cat: continue
            # Nearest class marker is heuristic; never trust ambiguous aliases.
            classes=list(re.finditer(r'\bclass\s+(\w+)',text[:m.start()])); owner=classes[-1][1] if classes else None
            e={'id':len(entries)+1,'name':name,'qualified_name':f'{owner}.{name}' if owner else name,'category':cat,'expression':expr,'source':str(p),'line':text.count('\n',0,m.start())+1,'status':'literal' if value else 'unresolved'}
            if value: e['normalized_color']=value
            elif cat in ('spacing','radius','numeric') and re.fullmatch(r'\d+(?:\.\d+)?',expr): e.update(status='literal',numeric_value=float(expr))
            elif cat=='typography':
                fields={}
                for f in re.finditer(r'\b(fontFamily|fontSize|fontWeight|height|letterSpacing|color)\s*:\s*([^,\n)]+)',expr): fields[f[1]]=f[2].strip()
                if fields: e['fields']=fields; e['status']='partial'
            entries.append(e)
        for m in re.finditer(r'\b(?:ThemeData|ColorScheme|TextTheme|TextStyle|Theme\.of|GoogleFonts\.\w+|EdgeInsets\.\w+|BorderRadius\.\w+)\b',text): references.append({'source':str(p),'line':text.count('\n',0,m.start())+1,'value':m[0]})
    for _ in range(len(entries)):
        changed=False
        for e in entries:
            if e['status']!='unresolved' or not re.fullmatch(r'(?:\w+\.)?\w+',e['expression']): continue
            expr=e['expression']; pool=[x for x in entries if x is not e and (x['qualified_name']==expr if '.' in expr else x['name']==expr)]
            if '.' not in expr and '.' in e['qualified_name']:
                local=[x for x in pool if x['qualified_name'].rsplit('.',1)[0]==e['qualified_name'].rsplit('.',1)[0]]
                if local: pool=local
            if len(pool)==1 and pool[0].get('normalized_color'):
                e.update(category='color',status='alias',normalized_color=pool[0]['normalized_color'],alias_of=pool[0]['id']); changed=True
        if not changed: break
    widgets=[]
    for d in widget_dirs:
        if not d.is_dir(): raise ValueError(f'Widget directory not found: {d}')
        for p in sorted(d.rglob('*.dart')):
            if p.is_symlink(): continue
            text=strip_comments(p.read_text(encoding='utf-8-sig'))
            for m in re.finditer(r'\bclass\s+(\w+)\s+extends\s+(?:StatelessWidget|StatefulWidget|ConsumerWidget|ConsumerStatefulWidget|HookWidget|HookConsumerWidget)\b',text): widgets.append({'name':m[1],'source':str(p),'line':text.count('\n',0,m.start())+1})
    return entries,references,widgets,sources


def key(x): return re.sub(r'[^a-z0-9]','',x.lower().removeprefix('--').removeprefix('color-'))


def compare(tokens,entries):
    out=[]
    for t in tokens:
        v=t.get('normalized_color'); n=t.get('name') or (t['property'] if t['property'].startswith('--') else '')
        named=[e for e in entries if n and key(n)==key(e['name'])]
        matches=[e for e in entries if v and e.get('normalized_color')==v]
        dynamic=[e for e in named if e['status']=='unresolved']
        conflict=[e for e in named if v and e.get('normalized_color') and e['normalized_color']!=v]
        classification='Unresolved dynamic value'; reason='Static comparison cannot establish this value.'; candidates=named
        if t['status']=='unresolved': pass
        elif v:
            if conflict: classification='Conflicting token'; reason='Same normalized name has a different literal color; owner authority review required.'; candidates=conflict+matches
            elif dynamic: classification='Unresolved dynamic value'; reason='Named Dart token is dynamic; exact value elsewhere does not resolve its role.'; candidates=dynamic+matches
            elif matches:
                classification='Exact match' if any(e['status']=='literal' for e in matches) else 'Existing alias'; reason='Identical RGBA value; semantic role still requires verification.'; candidates=matches
                if any(e['status']=='alias' and e in named for e in matches): classification='Existing alias'
            else: classification='Missing token'; reason='No identical statically resolved color in scanned files; do not substitute approximately.'; candidates=[]
        elif t['category'] in ('layout','component','typography') and re.fullmatch(r'\d+(?:\.\d+)?px',t['value']):
            num=float(t['value'][:-2]); matches=[e for e in entries if e.get('numeric_value')==num]; candidates=matches
            classification='Potential equivalent' if matches else 'Missing token'; reason='Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale.'
        elif named: classification='Potential equivalent' if not dynamic else 'Unresolved dynamic value'; reason='Name match only; inspect implementation and units.'
        out.append({'token_id':t['id'],'property':t['property'],'value':t['value'],'classification':classification,'candidate_ids':sorted({e['id'] for e in candidates}),'reason':reason})
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--theme-dir',type=Path,required=True); p.add_argument('--stitch-analysis',type=Path,required=True); p.add_argument('--output-dir',type=Path,required=True); p.add_argument('--widget-dir',type=Path,action='append',default=[]); a=p.parse_args()
    try:
        data=json.loads(a.stitch_analysis.read_text(encoding='utf-8')); 
        if data.get('schema_version')!='1.0' or data.get('kind')!='stitch-analysis' or not isinstance(data.get('tokens'),list): raise ValueError('Unsupported Stitch analysis schema')
        entries,refs,widgets,sources=scan(a.theme_dir,a.widget_dir); comparisons=compare(data['tokens'],entries)
        d={'schema_version':'1.0','kind':'flutter-theme-audit','theme_dir':str(a.theme_dir),'stitch_analysis_sha256':digest(a.stitch_analysis.read_bytes()),'sources':sources,'entries':entries,'references':refs,'widgets':widgets,'comparisons':comparisons,'limitations':['Heuristic Dart scan, not analyzer AST or runtime ThemeData. Imports, shadowing, nested comments, getters, computed expressions, inheritance and conditional themes may be unresolved.','Exact colors do not establish semantic equivalence; inspect roles. No nearest-color substitutions.']}
        lines=['# Flutter theme audit','','Read-only. No application files changed.','','## Inventory','| ID | Symbol | Category | Value / expression | Status | Source |','|---|---|---|---|---|---|']
        for e in entries: lines.append('| '+' | '.join(mdcell(x) for x in [e['id'],e['qualified_name'],e['category'],e.get('normalized_color',e['expression']),e['status'],f"{e['source']}:{e['line']}"])+' |')
        lines+=['','## Reconciliation','| Stitch ID | Value | Classification | Dart IDs | Reason |','|---|---|---|---|---|']
        for c in comparisons: lines.append('| '+' | '.join(mdcell(c[k]) for k in ('token_id','value','classification','candidate_ids','reason'))+' |')
        lines+=['','## Theme references']+['- '+mdcell(x) for x in refs]+['','## Shared widget candidates']+['- '+mdcell(x) for x in widgets]+['','## Limitations']+['- '+x for x in d['limitations']]
        output_pair(a.output_dir,'flutter-theme-audit',d,'\n'.join(lines)); print(f'{len(entries)} theme entries; {len(comparisons)} comparisons.'); return 0
    except Exception as e: print(f'Audit failed: {e}',file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
