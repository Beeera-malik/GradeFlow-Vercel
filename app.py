
import csv, io, json, os, html, ctypes, zipfile
from flask import Flask, request, send_file
app = Flask(__name__)
CPP_LIB=os.path.join(os.path.dirname(__file__),"libmarks.so")
def fallback(o,t):
 p=o/t*100 if t else 0
 g="A+" if p>=90 else "A" if p>=80 else "B" if p>=70 else "C" if p>=60 else "D" if p>=50 else "F"
 return round(p,2),g,"PASS" if p>=50 else "FAIL"
try:
 c=ctypes.CDLL(CPP_LIB)
 c.calculate_grade.argtypes=[ctypes.c_double,ctypes.c_double,ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_char),ctypes.POINTER(ctypes.c_char)]
 c.calculate_grade.restype=ctypes.c_int
except Exception: c=None
def calc(o,t):
 if c:
  p=ctypes.c_double(); g=ctypes.create_string_buffer(8); s=ctypes.create_string_buffer(8)
  if c.calculate_grade(o,t,ctypes.byref(p),g,s)==0:return round(p.value,2),g.value.decode(),s.value.decode()
 return fallback(o,t)
def esc(x):return html.escape(str(x),quote=True)
def records():
 try:
  data=json.loads(request.values.get("records","[]"))
  if not isinstance(data,list) or len(data)>500:return []
  out=[]
  for r in data:
   n,ro,su=str(r["name"])[:100],str(r["roll"])[:40],str(r["subject"])[:100]
   o,t=float(r["obtained"]),float(r["total"])
   if not n.strip() or not ro.strip() or not su.strip() or t<=0 or o<0 or o>t:return []
   p,g,s=calc(o,t);out.append(dict(name=n,roll=ro,subject=su,obtained=o,total=t,percentage=p,grade=g,status=s))
  return out
 except Exception:return []
def overall(rs):
 t=sum(x["total"] for x in rs);o=sum(x["obtained"] for x in rs)
 p,g,_=calc(o,t) if t else (0,"F","FAIL")
 return t,o,p,g,"PASS" if rs and all(x["status"]=="PASS" for x in rs) else "FAIL"
def hidden(rs):return '<input type="hidden" name="records" value="'+esc(json.dumps(rs,separators=(",",":")))+'">'
STYLE = """
:root{--cream:#f6f3e9;--paper:#fffdf7;--green:#244b3c;--sage:#dce7d9;--ink:#26352d;--muted:#718077;--line:#e4e5d9}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font-family:Arial,sans-serif}
header{background:var(--green);color:white;padding:25px max(22px,calc((100% - 1160px)/2));display:flex;justify-content:space-between;align-items:center}
.brand{font-size:27px;font-weight:800;letter-spacing:1px}.brand span{color:#d6c39b}.tag{font-size:11px;letter-spacing:1.4px;color:#dce7d9}
main{max-width:1160px;margin:28px auto;padding:0 20px}.intro h1{font-size:27px;margin:0 0 6px}.intro p{color:var(--muted);margin:0}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:20px 0}.card,.panel{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:0 5px 18px #34452d0a}
.card small{color:var(--muted);font-weight:bold;letter-spacing:1px}.card strong{display:block;font-size:27px;margin-top:7px;color:var(--green)}
.layout{display:grid;grid-template-columns:330px 1fr;gap:18px}.panel h2{font-size:17px;margin:0 0 16px}
label{display:block;font-size:12px;font-weight:bold;color:#5d6d62;margin:12px 0 6px}
input{width:100%;padding:11px;border:1px solid #d9ded4;border-radius:8px;background:#fffefb;font-size:14px}
button{border:0;border-radius:8px;background:var(--green);color:white;padding:11px 15px;font-weight:bold;cursor:pointer;font-size:13px}
.full{width:100%;margin-top:16px}.secondary{background:var(--sage);color:var(--green)}.danger{background:#f4e5df;color:#8b493a}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;color:#6d7b70;font-size:10px;padding:11px 7px;border-bottom:1px solid var(--line)}td{padding:12px 7px;border-bottom:1px solid #eff0e9}
.pass{color:#28734c;font-weight:bold}.fail{color:#b24e43;font-weight:bold}.empty{padding:34px;text-align:center;color:var(--muted)}
.note{background:#edf2e8;padding:12px;border-radius:9px;color:#526b59;font-size:12px;margin-top:14px}
footer{text-align:center;color:#899188;font-size:11px;padding:26px}
@media(max-width:820px){.layout{grid-template-columns:1fr}.cards{grid-template-columns:1fr 1fr}header{display:block}.tag{margin-top:8px}}
"""
def page(body):
 return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GradeFlow | Marksheet Generator</title><style>'+STYLE+'</style></head><body><header><div class="brand">GRADE<span>FLOW</span></div><div class="tag">MARKSHEET GENERATOR · RESULT REPORTING</div></header><main>'+body+'</main><footer>GradeFlow · University of Engineering and Technology, Taxila · Student project</footer></body></html>'
def sheet(name,roll,rs):
 t,o,p,g,s=overall(rs); lines=["UNIVERSITY OF ENGINEERING AND TECHNOLOGY, TAXILA","GRADEFLOW — STUDENT MARKSHEET","",f"Student: {name}",f"Roll Number: {roll}","","SUBJECT RESULTS","-"*70]
 for r in rs:lines.append(f'{r["subject"]}: {r["obtained"]:g}/{r["total"]:g} | {r["percentage"]:.2f}% | {r["grade"]} | {r["status"]}')
 lines += ["-"*70,f"Overall: {o:g}/{t:g}",f"Percentage: {p:.2f}%",f"Final Grade: {g}",f"Final Result: {s}","Pass threshold: 50%."]
 return "\n".join(lines)
@app.route("/",methods=["GET","POST"])
def home():
 rs=records();error="";act=request.form.get("action","")
 if act=="add":
  try:
   n=request.form.get("name","").strip();ro=request.form.get("roll","").strip();su=request.form.get("subject","").strip()
   o=float(request.form.get("obtained",""));t=float(request.form.get("total",""))
   if not n or not ro or not su:raise ValueError("Complete all student and subject fields.")
   if t<=0 or o<0 or o>t:raise ValueError("Marks must be between zero and total marks.")
   if any(x["roll"].casefold()==ro.casefold() and x["name"].casefold()!=n.casefold() for x in rs):raise ValueError("Roll number is already used by another student.")
   p,g,s=calc(o,t);rs.append(dict(name=n,roll=ro,subject=su,obtained=o,total=t,percentage=p,grade=g,status=s))
  except Exception as e:error=str(e) or "Enter valid marks."
 if act=="remove":
  try:
   i=int(request.form.get("index","-1"))
   if 0<=i<len(rs):rs.pop(i)
  except Exception:pass
 students={}
 for r in rs:students.setdefault(r["roll"],[]).append(r)
 passed=sum(overall(v)[4]=="PASS" for v in students.values())
 avg=sum(overall(v)[2] for v in students.values())/len(students) if students else 0
 body=f'<section class="intro"><h1>Student results, organised.</h1><p>Enter subject marks and generate complete individual marksheets with automatic grading.</p></section><div class="cards"><div class="card"><small>TOTAL STUDENTS</small><strong>{len(students)}</strong></div><div class="card"><small>PASSED</small><strong>{passed}</strong></div><div class="card"><small>CLASS AVERAGE</small><strong>{avg:.1f}%</strong></div></div><div class="layout"><section class="panel"><h2>Add student subject</h2>'
 if error:body+='<p class="fail">'+esc(error)+'</p>'
 body+='<form method="post">'+hidden(rs)+'<input type="hidden" name="action" value="add"><label>STUDENT NAME</label><input name="name" required placeholder="Student name"><label>ROLL NUMBER</label><input name="roll" required placeholder="26S-SET-01"><label>SUBJECT / COURSE</label><input name="subject" required placeholder="Subject name"><label>OBTAINED MARKS</label><input type="number" name="obtained" min="0" step="any" required><label>TOTAL MARKS</label><input type="number" name="total" min=".01" step="any" value="100" required><button class="full">＋ Add subject result</button></form><div class="note">Grades: A+ 90–100 · A 80–89 · B 70–79 · C 60–69 · D 50–59 · F below 50. Overall FAIL if any subject is below 50%.</div></section><section class="panel"><h2>Result register</h2>'
 if rs:
  body+='<div style="overflow-x:auto"><table><tr><th>STUDENT</th><th>ROLL NO.</th><th>SUBJECT</th><th>MARKS</th><th>%</th><th>GRADE</th><th>RESULT</th><th></th></tr>'
  for i,r in enumerate(rs):
   body+=f'<tr><td>{esc(r["name"])}</td><td>{esc(r["roll"])}</td><td>{esc(r["subject"])}</td><td>{r["obtained"]:g}/{r["total"]:g}</td><td>{r["percentage"]:.1f}%</td><td>{r["grade"]}</td><td class="{r["status"].lower()}">{r["status"]}</td><td><form method="post">{hidden(rs)}<input type="hidden" name="action" value="remove"><input type="hidden" name="index" value="{i}"><button class="danger">×</button></form></td></tr>'
  body+='</table></div><h2 style="margin-top:22px">Individual marksheets</h2><div class="actions">'
  for ro,group in students.items():body+=f'<form method="post" action="/download/one">{hidden(rs)}<input type="hidden" name="roll" value="{esc(ro)}"><button class="secondary">{esc(group[0]["name"])} · Download</button></form>'
  body+='</div><div class="actions"><form method="post" action="/download/all">'+hidden(rs)+'<button>Download all marksheets (ZIP)</button></form><form method="post" action="/download/csv">'+hidden(rs)+'<button class="secondary">Export CSV</button></form></div>'
 else:body+='<div class="empty">No results yet. Add the first subject using the form.</div>'
 body+='</section></div><p class="note">Records are carried in the current browser form, not stored in a permanent cloud database. Download CSV/ZIP regularly to keep a copy.</p>'
 return page(body)
@app.post("/download/one")
def one():
 rs=records();ro=request.form.get("roll","");group=[x for x in rs if x["roll"]==ro]
 if not group:return "No marksheet found",404
 return send_file(io.BytesIO(sheet(group[0]["name"],ro,group).encode()),as_attachment=True,download_name=f"GradeFlow_{ro}.txt",mimetype="text/plain")
@app.post("/download/all")
def all_sheets():
 rs=records()
 if not rs:return "No records",400
 groups={}
 for r in rs:groups.setdefault(r["roll"],[]).append(r)
 mem=io.BytesIO()
 with zipfile.ZipFile(mem,"w",zipfile.ZIP_DEFLATED) as z:
  for ro,group in groups.items():z.writestr(f"GradeFlow_{ro}.txt",sheet(group[0]["name"],ro,group))
 mem.seek(0);return send_file(mem,as_attachment=True,download_name="GradeFlow_All_Marksheets.zip",mimetype="application/zip")
@app.post("/download/csv")
def csv_export():
 rs=records()
 if not rs:return "No records",400
 out=io.StringIO();w=csv.writer(out);w.writerow(["Student Name","Roll Number","Subject","Obtained Marks","Total Marks","Percentage","Grade","Result"])
 for r in rs:w.writerow([r["name"],r["roll"],r["subject"],r["obtained"],r["total"],r["percentage"],r["grade"],r["status"]])
 return send_file(io.BytesIO(out.getvalue().encode("utf-8-sig")),as_attachment=True,download_name="GradeFlow_Results.csv",mimetype="text/csv")
if __name__=="__main__":app.run(host="0.0.0.0",port=int(os.environ.get("PORT","8000")))
