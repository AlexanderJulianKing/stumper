import subprocess,sys,re
for arg in sys.argv[1:]:
    call=['./submit','turn'+arg+'.json']
    while True:
        result=subprocess.run(call,stdout=subprocess.PIPE,text=True)
        out=result.stdout
        wait=re.search(r'\./submit --wait (\w+)',out)
        if wait:
            call=['./submit','--wait',wait[1]]
            continue
        print(out.split('-----')[0]+out[out.rfind('Hits so far:'):] if '-----' in out else out,flush=True)
        break
    if result.returncode or 'TURN '+arg+' of 100: no hit' not in out:break
