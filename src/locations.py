"""All frame storage in one place. If unset, both roots fall back to ./cache."""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(os.getenv('ASTRA_CACHE',ROOT/'cache'))
VAULT=Path(os.getenv('ASTRA_VAULT',CACHE))
def rollbase(key,tag='neg1'):
    on_vault=(tag=='neg1' and key[0] in 'CD') or (tag=='storm' and key=='R07')
    base=VAULT if on_vault or tag in ('iris','fork','flight2','cloud','gear','garden','sweep') else CACHE
    return base/'frames'/tag
def framepath(key,tag='neg1'):
    return rollbase(key,tag)/key
