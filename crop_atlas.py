import sys
import re
from pathlib import Path
from PIL import Image

atlas_path = Path(sys.argv[1])
txt_path = atlas_path.with_suffix(".atlas")

atlas = Image.open(atlas_path)

with open(txt_path, "r") as f:
    for line in f:
        m = re.search(
            r"name=(\S+)\s+x=(\d+)\s+y=(\d+)\s+w=(\d+)\s+h=(\d+)",
            line
        )

        if m:
            name, x, y, w, h = m.groups()
            x, y, w, h = map(int, (x, y, w, h))

            atlas.crop(
                (x, y, x + w, y + h)
            ).save(
                atlas_path.parent / f"output_GameAtlas/{name}.png"
            )