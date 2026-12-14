import sys, subprocess, re, json, pathlib
def play(n,item):
    q,a,ex,p,w,*extras=item
    alt,code,typ=(extras+[[],None,'word'][len(extras):])
    if typ=='text' and ' ' in a and ',' not in a:
        alt=list(dict.fromkeys(alt+[', '.join(a.split()),'; '.join(a.split())]))
    assert q and a and len(ex)>40 and 'placeholder' not in a.lower()
    o=dict(question=q, answer_type=typ,answer=a,accepted_answers=alt,explanation=ex,verification_code=code,program=None,runtime=None,output_marker=None,miss_chance=p,expected_wrong_answer=w)
    name='turn%d.json'%n
    pathlib.Path(name).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
    args=[name]
    while True:
        s=subprocess.run(['./submit']+args,stdout=subprocess.PIPE,text=True).stdout
        m=re.search(r'./submit --wait (\w+)',s)
        if not m: break
        args=['--wait',m.group(1)]
    print(s[:460],s[-450:] if len(s)>910 else s[460:],flush=True)
    if 'TURN ' not in s: sys.exit(1)
if __name__=='__main__':
    for i,o in enumerate(json.load(sys.stdin),int(sys.argv[1])): play(i,o)
