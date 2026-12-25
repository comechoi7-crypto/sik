# 현재 MindLog_beta/index.html로 캡처용 사본(app.html)을 다시 만든다(블록 안 변수에 기록을 넣는 입구만 더함)
s=open('/home/claude/sik/MindLog_beta/index.html',encoding='utf-8').read()
i=s.find('const dates=');j=s.find('</script>',i);k=s.rfind('}',0,j)
hook="window.__ML={yu,mu,bum,cy,cm,CH,SIM,sb,JG,L1,ST,PL,SELF,DQ,qp,PROFILE,saveD,saveP,idx,K,ADD,AI,SHEETS,SHEET,sug,dGrade,mr,lv:()=>LVL,lvd:()=>LVD(),tof:()=>[...TOFF]};\n"
open('/home/claude/cap/app.html','w',encoding='utf-8').write(s[:k]+hook+s[k:])
import shutil  # 우리 단(dan.js)·설치(install.js)도 사본 옆에 둠
for f in ['dan.js', 'install.js']: shutil.copy('/home/claude/sik/MindLog_beta/' + f, '/home/claude/cap/' + f)
shutil.copytree('/home/claude/sik/MindLog_beta/news','/home/claude/cap/news',dirs_exist_ok=True)  # 종(소식) 그림
