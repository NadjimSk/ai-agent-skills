"""Native-size side-by-side PNG comparison, no automatic acceptance."""
import argparse
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw
from common import read_png, digest, output_pair


def rectangle(s):
    try: v=tuple(map(int,s.split(',')))
    except ValueError: raise argparse.ArgumentTypeError('Use left,top,right,bottom integers')
    if len(v)!=4 or min(v)<0 or v[0]>=v[2] or v[1]>=v[3]: raise argparse.ArgumentTypeError('Invalid rectangle: left,top,right,bottom')
    return v


def crop(im,box):
    if box is None: return im
    if box[2]>im.width or box[3]>im.height: raise ValueError('Crop outside original image')
    return im.crop(box)


def save(im,path):
    if path.is_symlink(): raise ValueError(f'Refusing symlink output: {path}')
    im.save(path,format='PNG')


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--reference',type=Path,required=True); p.add_argument('--actual',type=Path,required=True); p.add_argument('--output-dir',type=Path,required=True); p.add_argument('--reference-crop',type=rectangle); p.add_argument('--actual-crop',type=rectangle); p.add_argument('--difference',action='store_true',help='Generate overlay and difference only for identical compared dimensions'); a=p.parse_args()
    try:
        paths=[a.reference,a.actual]; originals=[read_png(x) for x in paths]; boxes=[a.reference_crop,a.actual_crop]; images=[crop(x,b) for x,b in zip(originals,boxes)]; r,t=images
        if a.difference and r.size!=t.size: raise ValueError('Difference requires equal compared dimensions; no implicit resize. Use explicit crops only if justified.')
        w=max(240,r.width)+max(240,t.width)+36; h=max(r.height,t.height)+76
        if w*h>65_000_000: raise ValueError('Comparison canvas exceeds 65 megapixels')
        a.output_dir.mkdir(parents=True,exist_ok=True)
        products=['comparison.png']+(['overlay.png','difference.png'] if a.difference else [])
        targets=[a.output_dir/n for n in products+['visual-comparison.json','visual-comparison.md']]
        if any(x.resolve()==y.resolve() for x in targets for y in paths): raise ValueError('Output would overwrite an original screenshot')
        if any(x.is_symlink() for x in targets): raise ValueError('Refusing symlink outputs')
        canvas=Image.new('RGB',(w,h),'#DDE2E7'); draw=ImageDraw.Draw(canvas); offsets=[12,max(240,r.width)+24]
        for label,im,original,x in zip(('STITCH REFERENCE','FLUTTER ACTUAL'),images,originals,offsets):
            draw.text((x,10),label,fill='#142334'); draw.text((x,26),f'Original: {original.width} x {original.height} px',fill='#142334'); draw.text((x,42),f'Shown: {im.width} x {im.height} px (1:1)',fill='#142334'); canvas.paste(im,(x,62),im)
        save(canvas,a.output_dir/'comparison.png')
        if a.difference:
            def composite(im):
                bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im); return bg.convert('RGB')
            x,y=map(composite,images); save(Image.blend(x,y,.5),a.output_dir/'overlay.png'); save(ImageChops.difference(x,y),a.output_dir/'difference.png')
        records=[{'path':str(path),'sha256':digest(path.read_bytes()),'original_size':list(orig.size),'compared_size':list(im.size),'crop_ltrb':box,'scale':1,'aspect_ratio':orig.width/orig.height} for path,orig,im,box in zip(paths,originals,images,boxes)]
        d={'schema_version':'1.0','kind':'visual-comparison','reference':records[0],'actual':records[1],'original_dimensions_equal':originals[0].size==originals[1].size,'compared_dimensions_equal':r.size==t.size,'alignment':'top-left, native pixels, no registration or resizing','artifacts':products,'genuine_visual_inspection':'NOT VERIFIED','acceptance':'NOT ASSESSED','limitations':['System bars, DPR, fonts and live content can differ. Dimensions and pixel differences are not acceptance evidence on their own.','Side-by-side alpha composited onto neutral canvas. Optional overlay/difference use white background and equal-sized native crops.']}
        lines=['# Visual comparison','','**Genuine visual inspection: NOT VERIFIED. Acceptance: NOT ASSESSED.**','','| Image | Original px | Shown px | Explicit crop LTRB | Scale |','|---|---|---|---|---|']
        for label,rec in zip(('Reference','Actual'),records): lines.append(f"| {label} | {rec['original_size']} | {rec['compared_size']} | {rec['crop_ltrb']} | 1:1 |")
        lines+=['','Alignment: '+d['alignment'],'','Artifacts: '+', '.join(products),'','## Manual review required','Inspect both originals and comparison with vision. Record concrete discrepancies, correct, recapture and repeat. Never infer approval from differences alone.','','## Limitations']+['- '+x for x in d['limitations']]
        output_pair(a.output_dir,'visual-comparison',d,'\n'.join(lines)); print('Comparison created; visual inspection NOT VERIFIED.'); return 0
    except Exception as e: print(f'Comparison failed: {e}',file=sys.stderr); return 1

if __name__=='__main__': sys.exit(main())
