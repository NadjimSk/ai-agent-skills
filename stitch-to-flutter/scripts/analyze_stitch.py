"""Static extraction of one explicitly selected Stitch export."""
import argparse
from collections import Counter, defaultdict
from html.parser import HTMLParser
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile
from common import color, digest, read_png, output_pair, mdcell
import tinycss2 as css

REQUIRED = {'code.html','screen.png','DESIGN.md'}
MAX_TOTAL = 128 * 1024**2
MAX_FILE = 32 * 1024**2
MAX_ENTRIES = 4096


def archive_name(name):
    parts = name.rstrip('/').split('/')
    if ('\\' in name or not parts or any(not p or p in ('.','..') or ':' in p or p.endswith((' ','.')) or any(ord(c)<32 for c in p) or re.fullmatch(r'(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?',p) for p in parts)):
        raise ValueError(f'Unsafe archive path: {name!r}')
    return '/'.join(parts)


def load_export(path):
    """Never extract ZIP to filesystem. Validate all members before reading."""
    files = {}
    if path.is_dir():
        if path.is_symlink(): raise ValueError('Symlink export root')
        for name in REQUIRED:
            p = path / name
            if not p.is_file() or p.is_symlink(): raise ValueError(f'Missing or unsafe export file: {name}')
            if p.stat().st_size > MAX_FILE: raise ValueError(f'File too large: {name}')
            files[name] = p.read_bytes()
        return files
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        if len(infos)>MAX_ENTRIES or sum(i.file_size for i in infos)>MAX_TOTAL: raise ValueError('ZIP size/entry limit exceeded')
        seen = set(); members = {}
        for i in infos:
            n = archive_name(i.orig_filename); key = n.casefold()
            mode = (i.external_attr >> 16) & 0o170000
            if key in seen or mode not in (0,stat.S_IFREG,stat.S_IFDIR) or i.flag_bits & 1 or i.file_size>MAX_FILE:
                raise ValueError(f'Unsafe or duplicate ZIP entry: {n}')
            if i.file_size>1024**2 and i.file_size/max(i.compress_size,1)>1000: raise ValueError(f'Excessive compression ratio: {n}')
            seen.add(key)
            if not i.is_dir(): members[n]=i
        member_keys = {n.casefold() for n in members}
        for n in members:
            if any(str(p).casefold() in member_keys for p in PurePosixPath(n).parents if str(p)!='.'):
                raise ValueError(f'ZIP file/directory collision: {n}')
        roots = {str(PurePosixPath(n).parent) for n in members if PurePosixPath(n).name in REQUIRED}
        candidates = [r for r in roots if all((f'{r}/' if r!='.' else '')+n in members for n in REQUIRED)]
        if len(candidates)!=1 or len(roots)!=1: raise ValueError('ZIP must contain exactly one complete screen revision; missing files or ambiguous roots')
        prefix = '' if candidates[0]=='.' else candidates[0]+'/'
        return {n:z.read(members[prefix+n]) for n in REQUIRED}


class HTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.nodes=[]; self.styles=[]; self.scripts=[]; self.assets=[]; self.active=None; self.buf=[]; self.start=0; self.stack=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs); line=self.getpos()[0]; idx=len(self.nodes)+1
        self.nodes.append({'id':idx,'tag':tag,'line':line,'classes':(a.get('class') or '').split(),'style':a.get('style') or '', 'parent_id':self.stack[-1][1] if self.stack else None,'text_excerpt':'','attributes':{k:v for k,v in attrs if k in ('role','type','aria-label','alt','id','name','width','height','disabled')}})
        if tag not in ('area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'): self.stack.append((tag,idx))
        for k in ('src','href','srcset','poster'):
            if a.get(k): self.assets.append({'source':'code.html','line':line,'tag':tag,'attribute':k,'value':a[k]})
        if tag in ('style','script'):
            self.active=tag; self.buf=[]; self.start=line
    def handle_data(self,data):
        if self.active: self.buf.append(data)
        elif self.stack and data.strip():
            node=self.nodes[self.stack[-1][1]-1]; node['text_excerpt']=(node['text_excerpt']+' '+data.strip()).strip()[:240]
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag: del self.stack[i:]; break
        if self.active==tag:
            (self.styles if tag=='style' else self.scripts).append((self.start,''.join(self.buf))); self.active=None
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs); self.handle_endtag(tag)


GROUPS = {
 'color':r'(?:.*color.*|background(?:-image)?|fill|stroke|opacity|.*gradient.*)',
 'typography':r'(?:font(?:-.*)?|line-height|letter-spacing|text-align|text-transform|white-space|text-overflow|word-break)',
 'layout':r'(?:display|position|inset.*|top|bottom|left|right|spacing|breakpoint|padding.*|margin.*|gap|row-gap|column-gap|align-.*|justify-.*|flex.*|grid.*|(?:min-|max-)?(?:width|height)|overflow.*|aspect-ratio|box-sizing|order)',
 'component':r'(?:border.*|outline.*|box-shadow|text-shadow|.*radius|cursor|appearance|transform|filter)'}


def group(prop):
    for name, pattern in GROUPS.items():
        if re.fullmatch(pattern,prop): return name
    return 'custom' if prop.startswith('--') else 'other'


class Analysis:
    def __init__(self): self.tokens=[]; self.unresolved=[]; self.assets=[]; self.breakpoints=[]; self.theme={}
    def add(self,prop,value,source,line,context='',status='extracted',name=None,conditions=None):
        value=value.strip(); g=group(prop)
        if re.search(r'\b(?:var|calc|min|max|clamp|env|theme|attr)\(',value) or value in ('inherit','initial','unset','revert','currentColor','currentcolor'):
            status='unresolved'
        t={'id':len(self.tokens)+1,'property':prop,'value':value,'source':source,'line':line,'context':context,'conditions':conditions or [],'category':g,'status':status}
        if name: t['name']=name
        normalized=color(value) if g in ('color','custom') or prop.startswith('border') or 'color' in (name or '').lower() else None
        if normalized: t['normalized_color']=normalized
        self.tokens.append(t)
        if status=='unresolved': self.unresolved.append({'token_id':t['id'],'reason':'Expression, unsupported utility or dynamic/context-dependent value'})
        for url in re.findall(r'url\(\s*[\'\"]?([^\)\'\"]+)',value): self.assets.append({'source':source,'line':line,'attribute':'css-url','value':url.strip()})
        return t
    def declarations(self,items,line,context,conditions=()):
        for d in css.parse_declaration_list(items,skip_comments=True,skip_whitespace=True):
            if d.type=='declaration':
                t=self.add(d.name if d.name.startswith('--') else d.lower_name,css.serialize(d.value),'code.html',line+d.source_line-1,context,conditions=list(conditions)); t['important']=d.important
            else: self.unresolved.append({'source':'code.html','line':line,'context':context,'reason':'Unsupported CSS declaration: '+str(getattr(d,'message',d.type))})
    def rules(self,rules,base,conditions=()):
        for r in rules:
            line=base+r.source_line-1
            if r.type=='qualified-rule': self.declarations(r.content,base,css.serialize(r.prelude).strip(),conditions)
            elif r.type=='at-rule':
                pre='@'+r.lower_at_keyword+' '+css.serialize(r.prelude).strip()
                if r.lower_at_keyword in ('media','supports','layer','container') and r.content is not None:
                    if r.lower_at_keyword in ('media','container'): self.breakpoints.append({'source':'code.html','line':line,'value':pre})
                    self.rules(css.parse_rule_list(r.content,skip_comments=True,skip_whitespace=True),base,(*conditions,pre))
                elif r.lower_at_keyword=='font-face' and r.content is not None: self.declarations(r.content,base,pre,conditions)
                else: self.unresolved.append({'source':'code.html','line':line,'reason':'Unsupported at-rule: '+pre})
            else: self.unresolved.append({'source':'code.html','line':line,'reason':'CSS parse error'})
    def config(self,script,line):
        # Parse only a restricted literal subset, never eval JS. Track leaves in recognized sections.
        if not re.search(r'\btailwind\.config\s*=',script): return
        m=re.search(r'\btailwind\.config\s*=\s*',script); s=script[m.end():]
        try:
            value,end=parse_js_literal(s)
            if not isinstance(value,dict): raise ValueError('expected object')
            if s[end:].strip().strip(';').strip(): raise ValueError('additional JavaScript')
            theme=value.get('theme',{}); sections={}
            if not isinstance(theme,dict): raise ValueError('theme is not object')
            for block in (theme,theme.get('extend',{})):
                if not isinstance(block,dict): continue
                for k in ('colors','fontFamily','fontSize','fontWeight','lineHeight','letterSpacing','spacing','borderRadius','boxShadow','screens','width','height','maxWidth'):
                    if isinstance(block.get(k),dict):
                        for n,v in flatten(block[k]):
                            key=(k,n); self.theme[key]=v
                            prop={'colors':'color','fontFamily':'font-family','fontSize':'font-size','fontWeight':'font-weight','lineHeight':'line-height','letterSpacing':'letter-spacing','spacing':'spacing','borderRadius':'border-radius','boxShadow':'box-shadow','screens':'breakpoint','width':'width','height':'height','maxWidth':'max-width'}[k]
                            val=', '.join(map(str,v)) if isinstance(v,list) else str(v)
                            self.add(prop,val,'code.html',line,'tailwind.config.theme.'+k,name=n,status='extracted' if not isinstance(v,(dict,list)) else 'unresolved')
                            if k=='screens': self.breakpoints.append({'source':'code.html','line':line,'value':n+': '+val})
        except (ValueError,RecursionError) as e: self.unresolved.append({'source':'code.html','line':line,'reason':'Tailwind config not supported as literal: '+str(e)})
    def utility(self,raw,node):
        # split prefixes only outside arbitrary bracket values
        parts=re.split(r':(?![^\[]*\])',raw); u=parts[-1]; prefixes=parts[:-1]; context=f"element {node['id']} <{node['tag']}> class {raw}"; line=node['line']; cond=prefixes
        if any(p in ('sm','md','lg','xl','2xl') or p.startswith(('min-','max-')) or ('screens',p) in self.theme for p in prefixes): self.breakpoints.append({'source':'code.html','line':line,'value':':'.join(prefixes)})
        def add(p,v,status='extracted'): self.add(p,v,'code.html',line,context,status,conditions=cond)
        static={'flex':('display','flex'),'inline-flex':('display','inline-flex'),'grid':('display','grid'),'block':('display','block'),'hidden':('display','none'),'flex-row':('flex-direction','row'),'flex-col':('flex-direction','column'),'flex-wrap':('flex-wrap','wrap'),'flex-1':('flex','1 1 0%'),'grow':('flex-grow','1'),'shrink-0':('flex-shrink','0'),'items-center':('align-items','center'),'items-start':('align-items','flex-start'),'items-end':('align-items','flex-end'),'justify-between':('justify-content','space-between'),'justify-center':('justify-content','center'),'justify-end':('justify-content','flex-end'),'text-center':('text-align','center'),'text-left':('text-align','left'),'text-right':('text-align','right'),'w-full':('width','100%'),'h-full':('height','100%'),'w-auto':('width','auto'),'overflow-hidden':('overflow','hidden'),'overflow-y-auto':('overflow-y','auto'),'overflow-x-auto':('overflow-x','auto'),'relative':('position','relative'),'absolute':('position','absolute'),'fixed':('position','fixed'),'border':('border-width','1px'),'rounded-full':('border-radius','9999px')}
        static.update({'items-stretch':('align-items','stretch'),'justify-start':('justify-content','flex-start'),'justify-around':('justify-content','space-around'),'justify-evenly':('justify-content','space-evenly'),'flex-none':('flex','none'),'flex-auto':('flex','1 1 auto'),'flex-nowrap':('flex-wrap','nowrap'),'overflow-auto':('overflow','auto'),'overflow-scroll':('overflow','scroll'),'overflow-visible':('overflow','visible'),'sticky':('position','sticky'),'whitespace-nowrap':('white-space','nowrap'),'break-words':('overflow-wrap','break-word'),'text-justify':('text-align','justify'),'rounded-none':('border-radius','0px'),'shadow-none':('box-shadow','none'),'border-none':('border-style','none'),'border-solid':('border-style','solid'),'border-dashed':('border-style','dashed'),'bg-transparent':('background-color','transparent'),'text-transparent':('color','transparent')})
        if u in static: add(*static[u],status='inferred'); return
        m=re.fullmatch(r'\[([\w-]+):(.+)\]',u)
        if m: add(m[1],m[2].replace('_',' ')); return
        # category selection for ambiguous text/bg/border utilities
        mapping={'bg':('background-color','colors'),'text':('color','colors'),'border':('border-color','colors'),'rounded':('border-radius','borderRadius'),'shadow':('box-shadow','boxShadow'),'font':('font-family','fontFamily'),'leading':('line-height','lineHeight'),'tracking':('letter-spacing','letterSpacing'),'p':('padding','spacing'),'px':('padding-inline','spacing'),'py':('padding-block','spacing'),'pt':('padding-top','spacing'),'pb':('padding-bottom','spacing'),'pl':('padding-left','spacing'),'pr':('padding-right','spacing'),'m':('margin','spacing'),'mx':('margin-inline','spacing'),'my':('margin-block','spacing'),'mt':('margin-top','spacing'),'mb':('margin-bottom','spacing'),'ml':('margin-left','spacing'),'mr':('margin-right','spacing'),'gap':('gap','spacing'),'gap-x':('column-gap','spacing'),'gap-y':('row-gap','spacing'),'w':('width','width'),'h':('height','height'),'min-w':('min-width','spacing'),'max-w':('max-width','maxWidth'),'min-h':('min-height','spacing'),'max-h':('max-height','spacing'),'opacity':('opacity','opacity'),'grid-cols':('grid-template-columns','grid'),'grid-rows':('grid-template-rows','grid'),'basis':('flex-basis','spacing'),'ring':('outline','colors')}
        for prefix in sorted(mapping,key=len,reverse=True):
            if not u.startswith(prefix+'-'): continue
            v=u[len(prefix)+1:]; prop,section=mapping[prefix]
            if v.startswith('[') and v.endswith(']'):
                v=v[1:-1].replace('_',' ')
                if prefix=='text' and re.match(r'(?:length:|[\d.]+(?:px|rem|em|vw|vh|%))',v): prop='font-size'; v=v.removeprefix('length:')
                elif prefix=='bg' and ('gradient(' in v or v.startswith('url(')): prop='background-image'
                elif prefix=='border' and re.fullmatch(r'[\d.]+(?:px|rem|em)',v): prop='border-width'
                elif prefix=='text' and not color(v) and not v.startswith(('color:','var(')): add('text-utility',v,'unresolved'); return
                if v.startswith('color:'): v=v[6:]
                add(prop,v); return
            if prefix=='text' and ('fontSize',v) in self.theme: prop,section='font-size','fontSize'
            if prefix=='font' and ('fontWeight',v) in self.theme: prop,section='font-weight','fontWeight'
            if (section,v) in self.theme:
                val=self.theme[section,v]; add(prop,str(val), 'inferred' if not isinstance(val,(list,dict)) else 'unresolved'); return
            if prefix=='text' and v in {'xs','sm','base','lg','xl','2xl','3xl','4xl','5xl','6xl','7xl','8xl','9xl'}:
                sizes={'xs':('0.75rem','1rem'),'sm':('0.875rem','1.25rem'),'base':('1rem','1.5rem'),'lg':('1.125rem','1.75rem'),'xl':('1.25rem','1.75rem'),'2xl':('1.5rem','2rem'),'3xl':('1.875rem','2.25rem'),'4xl':('2.25rem','2.5rem'),'5xl':('3rem','1'),'6xl':('3.75rem','1'),'7xl':('4.5rem','1'),'8xl':('6rem','1'),'9xl':('8rem','1')}
                size,height=sizes[v]; add('font-size',size,'inferred'); add('line-height',height,'inferred'); return
            if prefix=='rounded' and v in {'sm','md','lg','xl','2xl','3xl'}:
                add(prop,{'sm':'0.25rem','md':'0.375rem','lg':'0.5rem','xl':'0.75rem','2xl':'1rem','3xl':'1.5rem'}[v],'inferred'); return
            if prefix=='font' and v in ('thin','extralight','light','normal','medium','semibold','bold','extrabold','black'): add('font-weight',str(100*(['thin','extralight','light','normal','medium','semibold','bold','extrabold','black'].index(v)+1)),'inferred'); return
            if prefix in ('grid-cols','grid-rows') and v.isdigit(): add(prop,f'repeat({v}, minmax(0, 1fr))','inferred'); return
            if prefix=='opacity' and v.isdigit() and 0<=int(v)<=100: add(prop,str(int(v)/100),'inferred'); return
            if prefix=='border' and v.isdigit(): add('border-width',v+'px','inferred'); return
            if section in ('spacing','width','height') and re.fullmatch(r'\d+(?:\.\d+)?',v): add(prop,f'{float(v)*.25:g}rem','inferred'); return
            add(prop,raw,'unresolved'); return
        add('utility-class',raw,'unresolved')


def flatten(obj,prefix=''):
    for k,v in obj.items():
        n=prefix+('-' if prefix and k!='DEFAULT' else '')+(str(k) if k!='DEFAULT' else '')
        if isinstance(v,dict): yield from flatten(v,n)
        else: yield n,v


def parse_js_literal(s):
    """Small object/array/string/number/boolean parser; reject executable syntax."""
    pattern=re.compile(r'\s*(?:(//[^\n]*|/\*[\s\S]*?\*/)|([{}\[\]:,])|("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')|(-?\d+(?:\.\d+)?)|([A-Za-z_$][\w$-]*))')
    pos=0; count=0
    def nexttok():
        nonlocal pos,count
        while True:
            m=pattern.match(s,pos)
            if not m: raise ValueError('nonliteral JS near offset '+str(pos))
            pos=m.end(); count+=1
            if count>20000: raise ValueError('config too large')
            if not m[1]: return next(x for x in m.groups()[1:] if x is not None)
    def val(t,depth=0):
        if depth>40: raise ValueError('nesting limit')
        if t in ('{','['):
            obj={} if t=='{' else []; end='}' if t=='{' else ']'; x=nexttok()
            while x!=end:
                if t=='{':
                    key=scalar(x,True)
                    if nexttok()!=':': raise ValueError('missing colon')
                    if key in obj: raise ValueError('duplicate key: '+str(key))
                    obj[key]=val(nexttok(),depth+1)
                else: obj.append(val(x,depth+1))
                x=nexttok()
                if x==end: break
                if x!=',': raise ValueError('expected comma')
                x=nexttok()
            return obj
        return scalar(t)
    def scalar(t,key=False):
        if t.startswith(('"',"'")):
            # only simple escapes, no JS interpolation
            return re.sub(r'\\([\\\'\"])',r'\1',t[1:-1])
        if key and re.fullmatch(r'[\w$-]+',t): return t
        if t in ('true','false','null'): return {'true':True,'false':False,'null':None}[t]
        if re.fullmatch(r'-?\d+(?:\.\d+)?',t): return float(t) if '.' in t else int(t)
        raise ValueError('unsupported literal '+t)
    return val(nexttok()),pos


def design_md(a, text):
    """Recognize structured tables and named scalar bullet/key entries; preserve evidence."""
    header=None; section=''; fenced=False
    for line_no,line in enumerate(text.splitlines(),1):
        s=line.strip()
        if s.startswith(('```','~~~')): fenced=not fenced; continue
        if fenced: continue
        if s.startswith('#'): section=s.lstrip('# ').strip(); header=None; continue
        if s.startswith('|'):
            cells=[c.strip().strip('`*') for c in s.strip('|').split('|')]
            low=[c.lower() for c in cells]
            if any(c in ('token','name','property','role','color','colour') for c in low) and any(c in ('value','hex','color','colour','size') for c in low): header=low; continue
            if all(re.fullmatch(r':?-+:?',c) for c in cells): continue
            if header and len(cells)==len(header):
                row=dict(zip(header,cells)); name=next((row[k] for k in ('token','name','property','role','color','colour') if k in row),''); value=next((row[k] for k in ('value','hex','color','colour','size') if k in row and row[k]!=name),'')
                if name and value: a.add(md_property(name,value,section),value,'DESIGN.md',line_no,section,name=name); continue
        else: header=None
        m=re.match(r'^\s*(?:[-*]\s+)?(?:\*\*)?([\w][\w .\-/]{0,80}?)(?:\*\*)?\s*:\s*(.+)$',s)
        if m:
            name=m[1].strip(); value=m[2].strip().strip('`*'); prop=md_property(name,value,section)
            if prop!='other': a.add(prop,value,'DESIGN.md',line_no,section,name=name)
            else: a.unresolved.append({'source':'DESIGN.md','line':line_no,'reason':'Unrecognized structured entry','value':s})
    if not any(t['source']=='DESIGN.md' for t in a.tokens): a.unresolved.append({'source':'DESIGN.md','reason':'No recognized structured tokens; review prose manually'})


def md_property(name,value,section):
    n=name.lower().replace(' ','-'); sec=section.lower()
    if color(value) or 'color' in sec or 'colour' in sec or 'color' in n: return n if n.endswith('color') else 'color'
    if group(n)!='other': return n
    if 'spacing' in sec or 'spacing' in n: return 'spacing'
    if 'radius' in sec: return 'border-radius'
    if 'typography' in sec or 'font' in sec: return 'typography'
    return 'other'


def token_key(t):
    name=t.get('name') or (t['property'] if t['property'].startswith('--') else None)
    if name: return re.sub(r'[^a-z0-9]','',name.lower().removeprefix('--').removeprefix('color-'))
    return None


def findings(tokens):
    by_name=defaultdict(list); by_exact=defaultdict(list)
    for t in tokens:
        key=token_key(t); v=t.get('normalized_color',t['value'])
        if key: by_name[key].append(t)
        by_exact[(t['property'],v)].append(t['id'])
    conflicts=[]
    for k,ts in sorted(by_name.items()):
        vals={t.get('normalized_color',t['value']) for t in ts}
        if len(vals)>1: conflicts.append({'key':k,'token_ids':[t['id'] for t in ts],'values':sorted(vals),'reason':'Same normalized name, differing declarations; verify role, scope and authority'})
    return conflicts,[{'property':k[0],'value':k[1],'token_ids':v} for k,v in by_exact.items() if len(v)>1]


def analyze(path):
    files=load_export(path); a=Analysis(); h=HTML(); h.feed(files['code.html'].decode('utf-8-sig')); h.close()
    a.assets.extend(h.assets)
    for line,style in h.styles: a.rules(css.parse_stylesheet(style,skip_comments=True,skip_whitespace=True),line)
    for line,script in h.scripts: a.config(script,line)
    for node in h.nodes:
        if node['style']: a.declarations(node['style'],node['line'],f"element {node['id']} inline style")
        for u in node['classes']: a.utility(u,node)
    design_md(a,files['DESIGN.md'].decode('utf-8-sig'))
    im=read_png(io.BytesIO(files['screen.png'])); conflicts,duplicates=findings(a.tokens)
    inventory=Counter(n['tag'] for n in h.nodes)
    return {'schema_version':'1.0','kind':'stitch-analysis','input':str(path),'files':{n:{'sha256':digest(b),'bytes':len(b)} for n,b in sorted(files.items())},'screenshot':{'width':im.width,'height':im.height,'format':'PNG'},'tokens':a.tokens,'conflicts':conflicts,'duplicates':duplicates,'unresolved':a.unresolved,'breakpoints':a.breakpoints,'assets':a.assets,'inventory':dict(sorted(inventory.items())),'elements':h.nodes,'limitations':['Static declarations only; no computed cascade, specificity, inheritance, browser layout or JS execution.','Named conflicts and duplicates are candidates, not cascade errors.','Owner approval of the screen/version must be established separately.']}


def report(d):
    lines=['# Stitch analysis','',f"Screenshot: {d['screenshot']['width']} × {d['screenshot']['height']} px. Static extraction, not computed styles.",'', '## Source fingerprints']
    lines += [f"- {n}: `{v['sha256']}`" for n,v in d['files'].items()]
    lines += ['', '## Inventory', ', '.join(f'{k}: {v}' for k,v in d['inventory'].items()), '', '## Tokens', '| ID | Property / name | Value | Status | Source / context |','|---|---|---|---|---|']
    for t in d['tokens']:
        lines.append('| '+' | '.join(mdcell(x) for x in [t['id'],t['property']+' '+t.get('name',''),t['value'],t['status'],f"{t['source']}:{t['line']} {t['context']} {' '.join(t['conditions'])}"])+' |')
    for k in ('conflicts','duplicates','unresolved','breakpoints','assets'):
        lines += ['', '## '+k.title(), f'{len(d[k])} entries.'] + ['- '+mdcell(json.dumps(x,ensure_ascii=False)) for x in d[k]]
    lines += ['', '## Limitations']+['- '+x for x in d['limitations']]
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input',required=True,type=Path); p.add_argument('--output-dir',required=True,type=Path); a=p.parse_args()
    try:
        d=analyze(a.input); output_pair(a.output_dir,'stitch-analysis',d,report(d)); print(f"Extracted {len(d['tokens'])} declarations; {len(d['unresolved'])} unresolved entries."); return 0
    except Exception as e: print(f'Analysis failed: {e}',file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
