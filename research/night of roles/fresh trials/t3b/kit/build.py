import sys,json
d,files=sys.argv[1],sys.argv[2:]
L=open(sys.argv[0].replace("build.py","lines.json"),encoding="utf-8").read()
code="\n".join(open(f,encoding="utf-8").read() for f in files)
page="""<!doctype html><meta charset=utf-8><body style="margin:0"><canvas width=1080 height=1920></canvas><script>window.__error=null;window.onerror=(m,s,l)=>{window.__error=m+' line '+l};</script><script>window.LINES=%s;</script><script>
%s
</script><script>
const cx=document.querySelector('canvas').getContext('2d');
window.__faults=()=>[];
window.__frame=t=>{cx.save();cx.clearRect(0,0,1080,1920);render(cx,t);cx.restore();const l=LINES.find(l=>t>=l[1]&&t<l[2]);if(l){cx.font='bold 46px Arial';cx.textAlign='center';let w=l[3].split(' '),rows=[''];for(const x of w){const n=(rows[rows.length-1]+' '+x).trim();if(cx.measureText(n).width>980)rows.push(x);else rows[rows.length-1]=n}cx.fillStyle='rgba(0,0,0,.75)';cx.fillRect(20,1755,1040,140);cx.fillStyle='#fff';rows.forEach((r,i)=>cx.fillText(r,540,1810+i*58-(rows.length>2?20:0)))}};
</script>"""%(L,code)
open(d+"/page.html","w",encoding="utf-8").write(page)
