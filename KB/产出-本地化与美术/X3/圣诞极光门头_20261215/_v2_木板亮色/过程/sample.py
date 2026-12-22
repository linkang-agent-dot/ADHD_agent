from PIL import Image
from pathlib import Path
import sys
for n in sys.argv[1:]:
 p=Path(n)
 if not p.is_file():p=next(Path('过程/gpt').glob(n+'_0_*'))
 a=Image.open(p);a.thumbnail((760 if p.name.startswith('door') else 500,700))
 a.save('过程/thumb_'+p.stem.split('_0_')[0]+'.png')
