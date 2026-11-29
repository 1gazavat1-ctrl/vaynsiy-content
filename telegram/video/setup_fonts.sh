#!/usr/bin/env bash
set -e
mkdir -p fontpkg fonts && cd fontpkg
[ -f package.json ] || npm init -y >/dev/null
npm i -s @fontsource/oswald @fontsource/cormorant-garamond @fontsource/ibm-plex-mono @fontsource/ibm-plex-sans >/dev/null 2>&1
cd ..
pip install --break-system-packages -q fonttools brotli 2>/dev/null
python3 - <<'EOF'
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
import os
base='fontpkg/node_modules/@fontsource/'
specs={'oswald700':('oswald','oswald-{s}-700-normal.woff'),'oswald500':('oswald','oswald-{s}-500-normal.woff'),
 'corm700':('cormorant-garamond','cormorant-garamond-{s}-700-normal.woff'),'plexmono500':('ibm-plex-mono','ibm-plex-mono-{s}-500-normal.woff'),
 'plexsans600':('ibm-plex-sans','ibm-plex-sans-{s}-600-normal.woff'),'plexsans400':('ibm-plex-sans','ibm-plex-sans-{s}-400-normal.woff')}
for k,(pkg,pat) in specs.items():
    paths=[]
    for s in ['latin','cyrillic','latin-ext']:
        p=base+pkg+'/files/'+pat.format(s=s)
        if os.path.exists(p):
            f=TTFont(p); f.flavor=None; o=f'fonts/{k}_{s}.ttf'; f.save(o); paths.append(o)
    Merger().merge(paths).save(f'fonts/{k}.ttf')
print('fonts ok')
EOF
