"""Generate self-contained HTML demos from mockup.html."""
from pathlib import Path
import json, csv, zipfile
registry=[]
root=Path(__file__).resolve().parent
src=(root/'mockup.html').read_text()
out=root/'html'
out.mkdir(exist_ok=True)
groups={
'계정':[('login','로그인'),('signup','회원가입'),('recover','비밀번호 찾기'),('logout','로그아웃')],
'개인 업무':[('home','홈'),('search','검색'),('favorites','즐겨찾기'),('notifications','알림'),('tasks','내 작업'),('calendar','캘린더'),('drafts','내 초안')],
'프로젝트':[('projects','프로젝트 목록')]+list(zip('overview list kanban timeline calendar backlog sprint documents board report settings'.split(),'개요 목록 칸반 타임라인 캘린더 백로그 스프린트 문서 화이트보드 리포트 설정'.split())),
'지식 공간':[('spaces','공간 목록'),('space','제품팀'),('templates','템플릿'),('blog','블로그'),('trash','휴지통'),('permissions','구성원 및 권한')],
'문서':[('page','문서 보기'),('write','새 페이지'),('edit','편집'),('history','버전 기록'),('share','공유'),('files','첨부파일'),('whiteboard','우선순위 보드')],
'사용자와 관리':[('profile','프로필 설정'),('people','구성원'),('watch','구독'),('admin','시스템 관리'),('activity','활동 기록')]}
import ast
sections=ast.literal_eval(src.split('const sections=',1)[1].split('const detailNames',1)[0].strip())
slugs=[
'project-create task-create task-detail project-members',
'space-create personal-space space-info space-members space-files space-board',
'comments page-permissions move copy archive archived delete export compare restore',
'people-search user-detail following followers',
'password notification-settings my-activity',
'admin-users admin-groups admin-permissions admin-projects admin-spaces admin-templates admin-security admin-mail admin-index admin-audit admin-backup admin-settings']
for (section,labels),names in zip(sections.items(),slugs,strict=True):
 groups[section+' · 상세']=list(zip(names.split(),labels,strict=True))
index=['''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DIMPage 화면 모음</title>
<style>body{font:15px/1.6 system-ui;color:#222941;background:#f7f8fc;max-width:1080px;margin:45px auto;padding:0 5%}b{color:#594bd3;font-size:22px}h1{margin:14px 0 4px}p{color:#5a667c}h2{font-size:17px;margin:28px 0 10px}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}a{background:white;padding:15px;border:1px solid #e3e5f1;border-radius:10px;text-decoration:none;color:inherit;font-weight:550}a:hover,a:focus{background:#584bd7;color:white}a:after{content:'↗';float:right;opacity:.55}</style>
<b>DIMPage</b><h1>화면 모음</h1><p>각 화면은 별도 HTML로 열립니다. 계정 외 화면은 데모로 바로 시작합니다.</p>''']
actions={'write':'edit(true)','edit':'edit(false)','history':'historyView()','share':'share()','files':'filesView()','whiteboard':"openBoard('roadmap','문서 탐색 시간 단축')"}
for group,items in groups.items():
 index.append(f'<section><h2>{group}</h2><div>')
 for name,label in items:
  filename=('project-' if group=='프로젝트' and name!='projects' else '')+name+'.html'
  route=label
  setup='signed=true;'
  after=''
  if name in ('compare','restore'):
   setup+="if(!localStorage.getItem(key)){pages[0].v.unshift(['2분기 제품 로드맵','이번 분기에는 검색 경험을 개선합니다.']);save()}"
  if group=='계정':
   setup='signed=false;'
   route='홈'
   after='login('+json.dumps(label)+')' if name!='logout' else 'logout()'
  elif group=='프로젝트' and name!='projects':
   route='프로젝트'
   setup+='project=projects[0];view='+json.dumps(label)+';'
   if name in ('backlog','sprint'):setup+='if(!project.agile)project=projects.find(x=>x.agile)||project;'
   if name=='board':after="openBoard('project0',project.name)"
  elif group=='문서':
   route='0'
   if name=='history':
    setup+="if(!localStorage.getItem(key)){pages[0].v.unshift(['2분기 제품 로드맵','이번 분기에는 검색 경험을 개선합니다.']);save()}" 
   after='if(page){'+actions.get(name,'')+'}'
  code='if(!location.hash||location.hash.slice(1)===encodeURIComponent('+json.dumps(route)+')){'+setup+'history.replaceState(null,"","#"+encodeURIComponent('+json.dumps(route)+'));render();'+after+'}else{signed=true;render()}'
  if group=='계정':code=setup+'render();'+after
  html=src.replace('window.scrollTo(0,0)};render()', 'window.scrollTo(0,0)}').replace('</html>','<script>'+code+'</script></html>')
  registry.append([filename[:-5],group,label,route,'html/'+filename])
  (out/filename).write_text(html)
  index.append(f'<a href="{filename}">{label}</a>')
 index.append('</div></section>')
(out/'index.html').write_text(''.join(index)+'</html>')
assert len(set(row[0] for row in registry))==len(registry)
with (root/'screen-map.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['화면 ID','메뉴','화면명','목업 시작 경로','HTML'])
 writer.writerows(registry)
with zipfile.ZipFile(root/'DIMPage-HTML.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for name in ['html/index.html','screen-map.csv','development.md','mockup.html','build_screens.py']+[row[-1] for row in registry]:
  z.write(root/name,name)
