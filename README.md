# 👋 Hi, I’m PAKR TASOO. U can call me Dinho
- `👀 I’m interested in Machine Learning(ML)`
- `👨‍🎓 I’m currently learning Electronic engineering & ML`
- `🏛 Kwangwoon Univ. Electronic engineering`
*******
<details>
<summary>About Me </summary>
<span>
  <a href="https://www.instagram.com/dinho_itt/">
    <img src="https://img.shields.io/badge/Instagram-ff69b4?style=plastic&logo=Instagram&logoColor=white"/>
  </a>
</span>
</summary>

## 블로그 운영

- 한국어 원문은 `_posts/`, 영어 글은 `_english/`에 둡니다. 두 언어가 같은 Jekyll 테마를 사용합니다.
- 영어 글은 기존 파일의 머리말을 참고해 `lang: en`, `layout: post`, `permalink: /en/posts/영문-슬러그/`를 지정합니다. 주소에는 영문 소문자, 숫자, 하이픈을 사용합니다.
- `translation_key`에는 한국어 파일명 앞의 날짜를 따옴표로 감싸 적습니다. 예를 들어 `'2026-09-14'`입니다. 같은 날짜에 여러 글을 쓸 때는 양쪽 머리말에 동일한 고유 키를 넣습니다. 예를 들어 `'2026-09-14-02'`처럼 날짜로 시작합니다.
- `date`와 `categories`는 원문과 같게 유지합니다. 영어판의 `last_modified_at`에는 실제로 번역하거나 내용을 수정한 날짜를 적습니다.
- 카테고리 이름은 `_data/topics.yml`에서 관리합니다. 새 주제의 목록 주소는 `category/`와 `en/category/`에 기존 파일과 같은 방식으로 추가합니다.
- 영어 목록은 최신 글부터 5편씩 나눕니다. 마지막 페이지에는 남은 글을 모두 표시합니다. 한 페이지에 5편을 유지하려면 51번째 글부터 5편씩 늘어날 때마다 `en/posts/page/`에 다음 번호의 파일을 추가합니다. 모든 글은 페이지 수와 관계없이 글 목록과 사이트맵에 자동으로 들어갑니다.
- 포트폴리오의 한영 소개와 과제 설명은 `_data/portfolio.yml`, 논문 정보는 `_data/publications.yml`에서 수정합니다.

### 배포 전 검사

저장소 루트에서 아래 명령으로 배포용 HTML과 XML을 확인합니다.

```powershell
$env:JEKYLL_ENV = 'production'
bundle exec jekyll build --destination _work/site
python -X utf8 _scripts/check_site.py _work/site
```

아직 번역하지 않은 원문이 있으면 검사 명령 끝에 `--allow-untranslated`를 붙일 수 있습니다.
`/sitemap.xml`은 `/sitemap-ko.xml`과 `/sitemap-en.xml`을 가리킵니다. Jekyll이 배포할 때마다 언어별 글과 공개 HTML 페이지를 읽어 세 파일을 생성합니다. 인증용 HTML과 RSS는 사이트맵에서 제외합니다.
