"""Export one Markdown manuscript. Run once per language."""
from pathlib import Path
import sys, subprocess, shutil
import pypandoc, typst

def export(src, out):
    if not src.is_file() or src.suffix.lower() != ".md":
        raise ValueError("Expected a Markdown file")
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError("Use an empty destination")
    for f in src.parent.iterdir():
        if f.is_file() and f.suffix.lower() in {".jpg",".jpeg",".png"}:
            shutil.copyfile(f,out/f.name)
    base = [pypandoc.get_pandoc_path(),src.name,"--standalone","--from=markdown+tex_math_dollars"]
    for fmt,ext in [("docx","docx"),("latex","tex"),("typst","typ")]:
        target=out/(src.stem+"."+ext)
        subprocess.run(base+["-t",fmt,"-V","geometry:margin=1in","-V","fontsize:12pt","-o",str(target)],
                       cwd=src.parent,check=True)
    text=target.read_text(encoding="utf-8")
    target.write_text(text+'\n',encoding='utf-8')
    typst.compile(str(target),output=str(target.with_suffix(".pdf")),root=str(out))

if __name__=="__main__":
    export(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
