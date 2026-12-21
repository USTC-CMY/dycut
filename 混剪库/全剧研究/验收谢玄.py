"""只读检查 WorkBuddy 交付。 python 验收谢玄.py 5 检查前五期，默认全部。"""
import csv, json, re, sys
from pathlib import Path
from collections import Counter

base = Path(__file__).resolve().parent
root = base / "谢玄研究"
catalog = json.loads((base/"资料总目.html").read_text("utf8").split('id="data">',1)[1].split("</script>",1)[0])
durations = {r[3]:int(r[6]) for r in catalog if r[0]=="谢玄1991"}
with (base/"WorkBuddy清单.tsv").open(encoding="utf-8-sig") as f:
    tasks = list(csv.DictReader(f,delimiter="\t"))
if len(tasks)!=len(durations) or set(durations)!={r["地址"] for r in tasks}:
    sys.exit("清单与资料总目不一致")
end = int(sys.argv[1]) if len(sys.argv)>1 else len(tasks)
if not 1<=end<=len(tasks):
    sys.exit("期号超出范围")
counts = Counter()
for task in tasks[:end]:
    n = task["序号"].zfill(2)
    url = task["地址"]
    size = durations[url]
    source = root/"转写稿"/f"谢玄_{n}.md"
    note = root/"整理笔记"/f"谢玄{n}_整理.md"
    media = root/"_音频缓存"/f"谢玄_{n}.m4s"
    if not source.exists() and not note.exists():
        counts["未交稿"]+=1
        continue
    raw, notes = [p.read_text("utf-8-sig") if p.exists() else "" for p in (source,note)]
    stamps = [60*int(m)+int(s) for m,s in re.findall(r"^\[(\d+):(\d{2})\][ \t]+\S",raw,re.M)]
    headings = {k for k in "核心观点 论证过程 人物理解 哲学思考 历史知识 前后呼应".split()
                if re.search(r"^## +"+k+r"[^\n]*\n\s*[^#\s]",notes,re.M)}
    issues = []
    if url not in raw: issues.append("来源")
    if len(headings)!=6 or re.search("待补充|待深读|TODO",notes): issues.append("笔记")
    if not stamps or stamps!=sorted(set(stamps)): issues.append("时序")
    seconds = None
    if media.exists():
        try:
            import av
            with av.open(str(media)) as stream:
                seconds = sum(f.samples/f.sample_rate for f in stream.decode(audio=0))
            if abs(seconds-size)>2: issues.append("时长")
        except Exception as exc:
            issues.append(type(exc).__name__)
    if "20秒分块" in raw:
        expected = set(range(0,size,20))
        missing = sorted(expected-set(stamps))
        if missing: issues.append("空块秒"+str(missing[:8]))
    counts["待查" if issues else "结构通过"]+=1
    print(n, "目录秒",size,"解码秒",round(seconds,2) if seconds else "未核","时间块",len(stamps),"栏目",len(headings),*issues)
print(dict(counts),"未核语义、听写和说话人")
sys.exit(int(bool(counts["未交稿"] or counts["待查"])))
