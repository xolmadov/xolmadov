from datetime import date, timedelta
from urllib.request import Request, urlopen
from pathlib import Path
import re

def calendar():
    req = Request('https://github.com/users/xolmadov/contributions',
                  headers={'User-Agent': 'xolmadov-profile-calendar'})
    with urlopen(req, timeout=30) as response:
        page = response.read().decode()
    days = re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"', page)
    counts = re.findall(r'>(No|[0-9,]+) contributions? on ', page)
    if len(days) < 360 or len(counts) != len(days):
        raise ValueError(f'Unexpected calendar format: {len(days)} days, {len(counts)} totals')
    return sorted((date.fromisoformat(d), int(l)) for d,l in days), sum(
        int(c.replace(',', '')) for c in counts if c != 'No')

days, total = calendar()
active = sum(level > 0 for _, level in days)
best = streak = 0
for _, level in days:
    streak = streak + 1 if level else 0
    best = max(streak, best)
print(days[0], days[-1], total, active, best)
out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="300" viewBox="0 0 1080 300">
<style>
text{font-family:Consolas,monospace}
@keyframes light{0%,100%{opacity:1}50%{opacity:.5}}
@media(prefers-reduced-motion:no-preference){.lit{animation:light 4s ease-in-out infinite}}
</style>
<rect width="1080" height="300" fill="#09090f"/>
<text x="57" y="43" font-size="16" letter-spacing="4" fill="#ff405b">GITHUB ACTIVITY</text>''']
out.append(f'<text x="1023" y="43" font-size="16" text-anchor="end" fill="#b9aab2">{days[0][0]:%d %b %Y} - {days[-1][0]:%d %b %Y}</text>')
for x, (label, value) in zip([57,420,760], [('Contributions',total),('Active days',active),('Best streak',f'{best}d')]):
    out.append(f'<text x="{x}" y="116" fill="#fff4ef" font-size="52">{value}</text>')
    out.append(f'<text x="{x+len(str(value))*30+17}" y="113" fill="#e2cfd6" font-size="19">{label}</text>')
start = days[0][0] - timedelta(days=(days[0][0].weekday()+1)%7)
columns = (days[-1][0] - start).days // 7 + 1
for day, level in days:
    col, row = divmod((day-start).days, 7)
    x = 57 + col * (952/(columns-1))
    color = ['#201b26','#6c1029','#b50f36','#f12445','#ff8791'][level]
    anim = f' class="lit" style="animation-delay:-{col*.08:.2f}s"' if level else ''
    out.append(f'<rect x="{x:.1f}" y="{150+row*17}" width="14" height="14" rx="2" fill="{color}"{anim}/>')
Path('activity.svg').write_text('\n'.join(out) + '</svg>\n', encoding='utf-8')

