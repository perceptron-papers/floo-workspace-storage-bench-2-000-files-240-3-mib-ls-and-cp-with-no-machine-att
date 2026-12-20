import json, os, subprocess, time
os.environ["PATH"] = os.path.expanduser("~/.local/bin") + ":" + os.environ["PATH"]
def floo(*a, check=True):
    r = subprocess.run(["floo","--json","--org","floo-org",*a], capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(f"{a} rc={r.returncode} {r.stdout} {r.stderr}")
    return r
TASK = r'''
import hashlib, json, os, time
t0=time.time(); os.makedirs("/work/ws", exist_ok=True)
block = (b"perceptron-workspace-" * 6000)[:131072]  # 128 KiB
manifest=[]
for i in range(2000):
    data = block[:131000] + i.to_bytes(4,"little") + block[131004:]
    p=f"/work/ws/file-{i:04d}.bin"; open(p,"wb").write(data)
    if i % 500 == 0: manifest.append({"i":i,"sha256":hashlib.sha256(data).hexdigest()[:16]})
total=sum(os.path.getsize(f"/work/ws/{f}") for f in os.listdir("/work/ws"))
open("/work/manifest.json","w").write(json.dumps({"files":2000,"total_bytes":total,"samples":manifest}))
print(json.dumps({"files":2000,"total_mib":round(total/1048576,1),"inner_s":round(time.time()-t0,3)}))
'''
res={}
t0=time.perf_counter()
r=floo("sandboxes","create","--app","perceptron-comparisons-1220","--size","small","--keep-warm","0","--timeout","900")
d=json.loads(r.stdout); sb=d["data"]["id"] if "data" in d else d["id"]
res["create_s"]=round(time.perf_counter()-t0,3); res["sandbox_id"]=sb
try:
    t0=time.perf_counter(); r=floo("sandboxes","exec",sb,"--","python3","-c",TASK)
    res["write_exec_wall_s"]=round(time.perf_counter()-t0,3); res["write_stdout"]=r.stdout.strip()[-500:]
    t0=time.perf_counter(); r=floo("sandboxes","ls",sb,"/work")
    res["ls_wall_s"]=round(time.perf_counter()-t0,3); res["ls_out"]=r.stdout.strip()[-500:]
    t0=time.perf_counter(); r=floo("sandboxes","cp",f"{sb}:/work/manifest.json","./manifest-out.json")
    res["cp_manifest_wall_s"]=round(time.perf_counter()-t0,3); res["cp_out"]=r.stdout.strip()[-300:]
    res["manifest"]=json.load(open("manifest-out.json"))
finally:
    floo("sandboxes","terminate",sb,"--yes-i-know-this-destroys-data",check=False)
print(json.dumps(res,indent=2)); json.dump(res,open("results.json","w"),indent=2)
