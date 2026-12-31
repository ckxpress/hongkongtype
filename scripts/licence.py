# add the OFL notice to a font's metadata and allow installable embedding. usage: licence.py font...
import sys
from fontTools.ttLib import TTFont
N={0:'Copyright 2026 The Hong Kong Type Project Authors (https://github.com/ckxpress/hongkongtype)',
   13:'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
   14:'https://openfontlicense.org'}
for p in sys.argv[1:]:
    f=TTFont(p)
    for i,t in N.items():
        f['name'].setName(t,i,3,1,0x409);f['name'].setName(t,i,1,0,0)
    f['OS/2'].fsType=0
    f.save(p)
