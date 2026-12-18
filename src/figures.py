"""Generate a self-contained SVG for the complete finite design."""
from fractions import Fraction


def render(table, path):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 810 570" role="img" aria-labelledby="title desc">',
             '<title id="title">Which screening order costs less?</title>',
             '<desc id="desc">Expected immediate minus deferred conversations for eight scripts and a five-hit screen. Positive values favour deferral. The table cells.csv gives exact fractions.</desc>',
             '<rect width="810" height="570" fill="#F8F7F2"/>',
             '<g text-anchor="middle" font-family="sans-serif" font-size="16" fill="#1b2829">',
             '<text x="405" y="38" font-size="24">Immediate minus deferred conversations</text>',
             '<text x="405" y="71">Number of first-stage flags</text>']
    for i in range(9):
        parts.append(f'<text x="{144+i*74}" y="106">{i}</text>')
        parts.append(f'<text x="82" y="{142+i*44}">{i}</text>')
    parts.append('<text transform="translate(37 316) rotate(-90)">Joint flags</text>')
    for (h, c), row in sorted(table.items()):
        gap = Fraction(row['stop_both']) - Fraction(row['defer'])
        bg = '#dceee8' if gap > 0 else '#f6e2d4' if gap < 0 else '#e5e8e7'
        x, y = 144+h*74, 136+c*44
        parts.append(f'<rect fill="{bg}" x="{x-36}" y="{y-21}" width="72" height="42"/>')
        label = f'{float(gap):+.2f}' if gap else 'Tie'
        parts.append(f'<text x="{x}" y="{y+6}">{label}</text>')
    parts.append('<text x="405" y="533">Positive favours deferral. Negative favours immediate checking.</text>')
    parts.append('<text x="405" y="556">Uniform order, eight scripts, five hits required. Blank cells are impossible.</text></g></svg>')
    path.write_text('\n'.join(parts)+'\n', encoding='utf-8')
