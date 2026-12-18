# 문서 협업 웹앱 구조 분석

[PRD](PRD.md) · [목업](mockup.html) · [전체 파일 목록](archive-files.csv) · [플러그인 키 목록](plugin-keys.csv)

## 분석 범위와 신뢰도

제공된 분할 압축 파일에서 1,818개 파일을 추출해 정적 분석했다. [파일 목록](archive-files.csv)과 [플러그인 키 목록](plugin-keys.csv)의 제품명과 공급사 식별자는 중립 표기로 대체했다. 본문의 경로와 키에도 같은 규칙을 적용했다. 해당 표기는 실행 설정에 사용할 수 없다.

- 최상위 웹앱 디렉터리를 기준으로 상대 경로를 표시했다.
- `WEB-INF/lib`가 빠진 웹앱이다. 서버 기동, 실제 저장 동작, 라이선스와 플러그인 활성화는 검증하지 않았다. 정적 화면에서 보이는 작업과 실제 권한 집행을 구분해야 한다.
- **화면**은 템플릿 또는 양식에 해당 표현이 존재한다는 뜻이다. **키**는 플러그인 식별자만 확인한 경우다. **표본**은 포함된 데모 데이터에 한정한다. 아래의 DIMPage 동작은 설계 제안이다.

## 1. 구조와 의존 관계

|영역|확인한 구조|설계에 주는 의미|
|---|---|---|
|화면 조립|Velocity .vm 390개. admin 113, pages 84, spaces 40, users 28, setup 26, template 20, 나머지 79개|관리·설치와 일상 문서 작업을 분리한다. 도움말과 부분 템플릿도 포함하므로 화면 수로 해석하지 않는다.|
|보기|pages/viewpage.vm에서 page와 view 문맥을 지정하고 접근 허용 관련 웹 패널 위치를 참조한다. decorators와 includes 디렉터리가 별도로 있다.|문서 본문, 공통 탐색, 권한 안내를 분리한다.|
|편집|pages/editpage.vm이 pages/includes/editpage-form.vm을 포함한다. 생성용 createpage-form.vm도 있다.|작성과 수정에 편집기를 공유하되 생성 위치와 기존 버전 검사는 구분한다.|
|웹 설정|WEB-INF/web.xml에 세션, 시작 파일과 오류 페이지 5개가 선언된다. urlrewrite.xml, sitemesh.xml, decorators.xml도 있다.|web.xml만으로 요청 경로 전체나 서버 처리 순서를 확정할 수 없다.|
|확장|WEB-INF/plugin-keys의 일반 목록 60개와 외부 목록 226개로 고유 키 286개다. META-INF/maven/bundled-libs.txt는 별도의 의존성 목록이다.|기능 수와 키 수는 다르다. 설정·공통 런타임용 키도 포함한다.|
|공동 편집|WEB-INF/packages/synchrony-standalone.jar 89,824,006바이트와 synchrony-interop, wiki-collaborative-editor-plugin 키가 있다.|협업 서비스가 중단돼도 읽기와 저장된 초안 복구가 가능한지 별도 검증한다.|
|설치 자료|WEB-INF/classes/com/vendor/wiki/setup/vendor-bundled-plugins.zip에는 README.TXT만 있다. 설명상 테스트용 자리다.|이 ZIP으로 설치된 플러그인 수를 추정하지 않는다.|

## 2. 작업별 근거와 제품 결정

|과업|근거 경로 또는 키의 끝부분|DIMPage 적용|
|---|---|---|
|홈·개인 탐색|화면 dashboard/dashboard.vm, users/myfavourites.vm, viewuserhistory.vm, viewmydrafts.vm|P0-05 최근·즐겨찾기·초안을 개인 영역에 둔다. 방문 이력과 문서 수정 이력은 분리한다.|
|공간 구성|화면 spaces/createspace.vm, createpersonalspace.vm, configurespacelogo.vm, choosetheme.vm|P0-01 팀 공간을 우선하고 개인 공간과 테마는 선택 기능으로 둔다.|
|구조 편집|화면 pages/children.vm, reorderpages.vm, copypage.vm, movepage-result.vm, listundefinedpages.vm|P0-02 이동 전 대상과 권한 변화를 알리고 연결이 끊긴 문서를 점검한다.|
|초안|화면 users/viewmydrafts.vm에서 이어쓰기, 이전 형식 보기, 폐기 가능 여부를 구분한다.|P0-09 읽기만 가능한 초안을 편집 가능으로 표시하지 않는다.|
|문서 버전|화면 pages/includes/previous-versions-table.vm에서 선택 비교와 복원·삭제 조건이 각각 보인다. pages/diffpages.vm도 있다.|P0-04 비교와 복원, P2-04 영구 삭제를 별도 작업으로 둔다.|
|권한|화면 admin/permissions/editglobalperms.vm, editdefaultspacepermissions.vm, spaces/permissions/editspaceperms.vm, pages/includes/pageperm-controls.vm|P0-06 전역·공간 기본값·개별 공간·문서 제한을 구별한다. 실제 상속 규칙은 실행 검증이 필요하다.|
|첨부|화면 pages/includes/attachments-table.vm, confirmattachmentversionremoval.vm, confirmattachmentremoval.vm|P0-08 전체 파일과 특정 버전의 삭제 확인 문구를 달리한다.|
|휴지통|화면 pages/viewtrash.vm, restoreexistingtrashitem.vm, restoretrashitem-confirm.vm, purgetrashitem-confirm.vm, emptytrashconfirm.vm|P0-10 복원 충돌, 한 건 영구 삭제, 전체 비우기를 구분한다.|
|검색·라벨|화면 search/searchpanel.vm, pages/advancedsearchtips.vm, labels/labels-editor.vm. 키 wiki-search|P0-05 기본 검색은 한 칸에 두고 필터를 펼칠 수 있게 한다.|
|대화·작업|화면 pages/addcomment-preview.vm, removecomment.vm. 키 wiki-inline-comments, wiki-inline-tasks, watch-button|P0-07 일반 댓글과 P1-01 인라인 검토, P1-03 구독·작업을 구분한다.|
|사람·알림|화면 users/peopledirectory-searchform.vm, viewfollowers.vm, viewfollowing.vm, editnotifications.vm|P1-05 사람 검색과 팔로우, 문서 구독을 별도로 관리한다.|
|지식 재사용|화면 pages/createpage-entervariables.vm, viewblogpostsbydate.vm. 키 wiki-business-blueprints, status-macro, expand-macro|P1-02 템플릿 변수와 블로그 날짜 탐색을 지원한다.|
|내보내기|화면 pages/exportword.vm, importexport/exportspace-welcome.vm, restoresuccessful.vm|P1-04 단일 문서 내보내기와 공간 단위 이전을 구분한다. PDF 제공 여부는 별도 확인한다.|
|운영|화면 admin/indexing/reindex.vm, viewindexqueue.vm, admin/longrunningtask.vm, admin/cluster/ 디렉터리|P2-03 색인 작업의 대기·진행·결과를 운영자에게 표시한다.|
|외부 서비스|키 wiki-tracker-content, tracker-integration-plugin, team-calendars|P2-02 문서 링크와 일정 연동은 기능별로 켜고 끈다. 동기화 방향은 미확인이다.|

## 3. 데모 공간에서 읽은 데이터 구조

설치 자료의 demo-space-10.2.13.xml.zip에 entities.xml, 첨부 파일 20개, exportDescriptor.properties가 있다. 데모 이름의 10.2.13은 웹앱의 버전 판정에 사용하지 않았다. entities.xml의 object 선언을 종류별로 집계했다.

|표본 객체|개수|DIMPage 설계 시 고려할 점|
|---|---:|---|
|Space / SpaceDescription|1 / 1|공간 정보와 설명 본문을 구분한다.|
|Page / BodyContent|33 / 12|페이지와 본문 레코드가 같은 수라고 가정하지 않는다. 이 수치로 현재 게시물 수를 판단할 수 없다.|
|Attachment / OutgoingLink|20 / 60|첨부 바이트와 문서 간 참조를 별도 검증한다.|
|ContentProperty / SpacePermission|114 / 39|문서 속성과 공간 권한을 본문과 구분해 복원한다.|
|wikiBandanaRecord / PluginSetting|6 / 4|설정 이전 시 지원하지 않는 항목을 보고한다.|
|User2ContentRelationEntity / wikiUserImpl|2 / 1|대상 사용자가 없을 때의 참조 처리 규칙을 둔다.|

이 표본은 내보내기 형식의 일부다. 실제 관계형 DB 스키마, 외래 키, 삭제 정책을 입증하지 않는다.

## 4. 남은 검증

문서 제한 상속, 공동 편집 충돌, 복원 시 권한과 링크 유지, 플러그인별 활성 상태는 별도 실행 검증이 필요하다.
