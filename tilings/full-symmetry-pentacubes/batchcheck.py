"""Keys and witness sizes."""
from pathlib import Path
home=Path(__file__).resolve().parent
labels={'P07':'K','P08':'E','P09':'S','P10':'J','P12':'M','P13':'B','P15':'Q',
        'P16':'H','P17':'A','P20':'R','P22':'G'}
by_size={21:'P08m P10m',25:'I L Y P N P08 P10',27:'V P12',33:'F P16m P20m',37:'P13 P15 P22m',39:'P17',45:'P16 P20',51:'U P07 P09m'}
minima={v:k for k,r in by_size.items()for v in r.split()}
assert len(minima)==23
