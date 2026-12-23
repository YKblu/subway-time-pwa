# 몇 분 거리? 지하철 역 찾기 (PWA · GitHub Pages 배포용)

수도권(기본) · 부산 · 대구 · 대전 · 광주 전국 5개 도시철도 권역(29개 노선 · 758개역) 소요시간 검색기입니다.

## 적용된 보안 설계
1. **데이터 분리 & XSS 방지**: 노선 데이터는 `data/stations.json`에만 보관하며, `index.html`은 모든 동적 문자열에 `esc()` 이스케이프를 적용합니다.
2. **스키마·연결성 검증**: `scripts/validate_stations.py`가 HEX 색상, 허용되지 않는 문자(`<>"'`), 역 개수 급감, 단절 역을 자동 차단합니다.
3. **자동 머지 금지(PR 승인)**: `.github/workflows/update-stations.yml`은 최소 권한(`contents: write`, `pull-requests: write`)과 커밋 SHA 고정 액션을 사용하며, `main`에 직접 push하지 않고 PR만 생성합니다.

## 배포 방법 (무료 GitHub Pages)
1. 이 폴더의 파일들을 새 GitHub 저장소에 업로드합니다.
2. **Settings → Pages → Build and deployment**에서 `main` / `/ (root)`를 선택하면 `https://<아이디>.github.io/<저장소명>/` 주소가 생성됩니다.
3. 스마트폰 브라우저에서 열어 **"홈 화면에 추가"**하면 앱처럼 쓸 수 있습니다.
