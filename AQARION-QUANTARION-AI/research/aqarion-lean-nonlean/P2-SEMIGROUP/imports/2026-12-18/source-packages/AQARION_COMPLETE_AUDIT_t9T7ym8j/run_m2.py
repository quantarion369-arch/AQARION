import json
import subprocess
from pathlib import Path

root=Path("/work")
cases=json.loads((root/"CASES.json").read_text())
results=[]

version=subprocess.run(
    ["M2","--version"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
)
(root/"macaulay2-version.txt").write_text(version.stdout)
if version.returncode:
    raise SystemExit(version.returncode)

for case in cases:
    name=case["name"]
    logfile=root/(name+".log")
    print("\n=== "+name+" ===",flush=True)
    command=[
        "timeout",str(case["timeout_seconds"]),
        "M2","--script",name+".m2",
    ]
    with logfile.open("w") as handle:
        process=subprocess.Popen(
            command,
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in process.stdout:
            handle.write(line)
            handle.flush()
            print(line,end="",flush=True)
        returncode=process.wait()

    text=logfile.read_text()
    passed=(
        returncode==0
        and case["success_marker"] in text
    )
    status=(
        "PASS" if passed
        else "TIMEOUT" if returncode==124
        else "FAIL_OR_INCOMPLETE"
    )
    row={
        "name":name,
        "status":status,
        "returncode":returncode,
        "timeout_seconds":case["timeout_seconds"],
    }
    results.append(row)
    (root/(name+".returncodes.json")).write_text(
        json.dumps(row,indent=2)+"\n"
    )
    (root/"M2-REPORT.json").write_text(
        json.dumps(results,indent=2)+"\n"
    )
    print("CASE_RESULT "+json.dumps(row),flush=True)

raise SystemExit(
    0 if all(row["status"]=="PASS" for row in results) else 1
)
