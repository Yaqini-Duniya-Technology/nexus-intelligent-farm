"""Render one reference-approved vector mark into reusable brand variants."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont
import cairosvg
A=Path(__file__).resolve().parents[1]/'nexus/farm_app/product_assets'
B=A/'brand';B.mkdir(exist_ok=True)

def lettering(text,font_path,size,x,y,colour,weight=700,tracking=0):
 font=TTFont(font_path)
 if 'fvar' in font:font=instantiateVariableFont(font,{'wght':weight},inplace=False)
 glyphs=font.getGlyphSet();cmap=font.getBestCmap();units=font['head'].unitsPerEm;scale=size/units;parts=[]
 for char in text:
  name=cmap.get(ord(char),'space');pen=SVGPathPen(glyphs);glyphs[name].draw(pen)
  parts.append(f'<path fill="{colour}" transform="translate({x:.3f} {y}) scale({scale} {-scale})" d="{pen.getCommands()}"/>')
  x+=font['hmtx'][name][0]*scale+tracking
 return ''.join(parts)

def mark(colour='#143B32'):
 return f'''<defs><mask id="holes"><rect width="150" height="140" fill="white"/><circle cx="30" cy="29" r="10" fill="black"/><circle cx="30" cy="105" r="10" fill="black"/><circle cx="108" cy="98" r="10" fill="black"/></mask></defs><g mask="url(#holes)" fill="none" stroke="{colour}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"><path d="M30 29v76M30 29l78 69V43"/><circle cx="30" cy="29" r="17"/><circle cx="30" cy="105" r="17"/><circle cx="108" cy="98" r="17"/></g><path fill="#97C7A3" d="M98 39Q89 8 139 2Q136 39 98 39Z"/><path d="M102 35l25-21" fill="none" stroke="{colour}" stroke-width="2"/><path fill="#97C7A3" d="M47 87Q68 75 88 83L95 91Q67 82 44 99Z"/><path fill="#6B9D75" d="M46 106Q72 88 99 98L96 106Q72 100 51 121H41Z"/><path fill="#D6A35A" d="M58 121Q78 106 98 111L92 121Z"/>'''

def svg(body,w,h,bg=None):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="NEXUS Autonomous Intelligent Farm">'+(f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else '')+body+'</svg>'
font=A/'fonts/montserrat-700.woff2';inter=A/'fonts/inter-400.woff2'
for name,col,bg in [('transparent','#143B32',None),('white','#143B32','#FFFFFF'),('dark','#FFFFFF','#143B32')]:
 body='<g transform="translate(10 4) scale(.9)">'+mark(col)+'</g>'+lettering('NEXUS',font,82,165,90,col)+lettering('AUTONOMOUS INTELLIGENT FARM',inter,14,169,120,col,400,1.3)
 (B/f'nexus-horizontal-{name}.svg').write_text(svg(body,650,145,bg))
 cairosvg.svg2png(url=str(B/f'nexus-horizontal-{name}.svg'),write_to=str(B/f'nexus-horizontal-{name}.png'),output_width=1950,output_height=435)
(B/'nexus-symbol.svg').write_text(svg(mark(),150,140))
(B/'nexus-stacked.svg').write_text(svg('<g transform="translate(150 12)">'+mark()+'</g>'+lettering('NEXUS',font,75,80,220,'#143B32')+lettering('AUTONOMOUS INTELLIGENT FARM',inter,12,82,251,'#143B32',400,.8),450,280))
icon=svg('<rect x="0" y="0" width="180" height="180" rx="38" fill="#143B32"/><g transform="translate(15 20)">'+mark('#FFFFFF')+'</g>',180,180)
(B/'nexus-app-icon.svg').write_text(icon);(A/'favicon.svg').write_text(icon)
for size in [192,512]:cairosvg.svg2png(bytestring=icon.encode(),write_to=str(B/f'nexus-icon-{size}.png'),output_width=size,output_height=size)
for name in ['nexus-symbol','nexus-stacked']:cairosvg.svg2png(url=str(B/(name+'.svg')),write_to=str(B/(name+'.png')),scale=3)
print('Master SVG/PNG brand variants rendered')
