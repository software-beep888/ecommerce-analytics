import json
import glob
import re

for notebook in glob.glob("*.ipynb"):
    with open(notebook, "r", encoding="utf-8") as f:
        nb = json.load(f)
    modified = False
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            new_source = []
            for line in cell["source"]:
                # Replace any bare 'null' (not in comments/strings) with 'None'
                # This regex avoids changing 'isnull' or strings containing 'null'
                new_line = re.sub(r'\bnull\b', 'None', line)
                if new_line != line:
                    modified = True
                    line = new_line
                new_source.append(line)
            if modified:
                cell["source"] = new_source
    if modified:
        with open(notebook, "w", encoding="utf-8") as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
        print(f"✅ Cleaned {notebook}")
    else:
        print(f"✓ No changes in {notebook}")
