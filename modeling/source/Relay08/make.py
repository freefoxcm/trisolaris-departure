from pathlib import Path
import sys
D=Path(__file__).resolve().parent
for src in ['yard','aperture','bay','refit','space','output']:
 exec(compile((D/(src+'.py')).read_text(encoding='utf-8-sig'),src+'.py','exec'))
