# KDJ-A1-2

Python 응용:API 활용 국내 여행지 추천 프로그램 개발

목차

[1. 프로그램 실행 및 설명](#1-프로그램-실행-및-설명)

[2. 실행 방법](#2-실행-방법)

[3. 기능 목록](#3-기능-목록)

[4. 프롬프트 카테고리](#4-프롬프트-카테고리)

[5. 프로젝트 구조](#5-프로젝트-구조)

[6. API 키 보안 관리 조치](#6-API-키-보안-관리-조치)

#

### 1. 프로그램 실행 및 설명
본 프로그램은 사용자가 입력한 여행 날짜(YYYY-MM-DD)를 바탕으로 Google Gemini API와 Kakao Local API를 조합하여 최적의 국내 여행지 및 맛집 정보를 추천하고, 종합 여행 리포트를 자동 생성해 주는 Python CLI 애플리케이션입니다.

    프로그램명: LLM & Map API 기반 국내 여행 추천 CLI 프로그램

    개발 환경: Python 3.10+

    주요 기술 스택: Google Generative AI (Gemini), Kakao Local Search API, Requests, Python-dotenv, Argparse

출력 결과: 실행 시 results/ 폴더 내에 데이터 수집 원본 JSON 파일과 최종 Markdown 리포트 파일이 자동 생성됩니다.


## API 호출 메서드(GET / POST) 선택 근거

본 프로그램은 RESTful API 설계 원칙과 각 API 서비스의 규격에 따라 최적의 HTTP 메서드를 선정하여 호출합니다.

---

### 1. Kakao Local API (맛집 검색): `GET` 메서드 채택

● **선택 메서드**: `GET`

● **채택 근거**

  1. **조회(Read) 중심 작업**: 맛집 키워드 검색은 서버의 자원(Resource)을 변경하거나 저장하지 않고, 기존에 저장된 장소 데이터를 **조회만 하는 안전한(Safe) 작업**입니다.

  2. **쿼리 파라미터 전달**: 검색어(`query`), 결과 개수(`size`) 등의 조건 데이터가 작고 단순하므로 URL의 Query Parameter 형식(`?query=전주+맛집&size=5`)으로 전달하는 것이 HTTP 스펙 규칙에 부합합니다.

  3. **캐싱 및 서버 부하 감소**: `GET` 요청은 HTTP 스펙상 캐싱이 가능하여 동일 키워드 조회 시 네트워크 효율성을 확보하기에 적합합니다.

---

### 2. Google Gemini API (1차 추천 및 리포트 생성): `POST` 메서드 채택

● **선택 메서드**: `POST`

● **채택 근거**

  1. **복잡하고 긴 프롬프트(Payload) 전송**: LLM에 전달되는 시스템 프롬프트, 포맷 요구사항, 컨텍스트 등의 데이터 크기가 매우 커서 URL 길이 제한(GET 방식의 한계)을 초과할 수 있으므로, HTTP **Request Body(JSON)**에 담아 보내는 `POST` 방식이 필수적입니다.

  2. **새로운 텍스트 생성(Create/Process)**: 단순 조회가 아닌 입력값(날짜, 컨텍스트)을 바탕으로 AI가 **새로운 텍스트 데이터(추천 결과 및 마크다운 리포트)를 실시간으로 생성 및 처리**하는 비등등성(Non-idempotent) 동작에 해당하므로 `POST` 메서드가 적합합니다.

  3. **민감한 파라미터의 바디 은닉**: 프롬프트 내부 구조나 구조화된 요청 데이터가 URL 브라우저 기록 및 서버 로그에 노출되지 않도록 HTTP Body에 암호화하여 전달합니다.

● **입력 날짜 기반 결과 캐싱 (API 비용 절감)**
 
 동일한 날짜로 재실행 시 기존 생성된 JSON 캐시 데이터를 활용하여 LLM 및 Map API 중복 호출 최소화

● **추천도시 키워드 정규화 (Kakao API 연동성 보장)**
 
 LLM이 반환한 광역/복합 지명(예: '전북 전주시', '제주특별자치도')에서 불필요한 행정구역 수식어를 제거하고 핵심 시/군 단위로 정규화하여 지도 검색 정확도 향상

#

### 2. 실행 방법

**1. 의존성 라이브러리 설치**

    pip install -r requirements.txt

*google-generativeai: Google Gemini AI와 통신하여 여행지 추천 및 마크다운 리포트를 생성하는 도구*

*requests: 카카오 지도 서버에 인터넷 요청을 보내 맛집 정보를 받아오는 도구*

*python-dotenv: .env 파일에 적어둔 보안 API 키를 안전하게 읽어오는 도구*

VS Cods 터미널에 입력하여 라이브러리 설치

**2. 명령어 실행**

-date 또는 --date 옵션으로 여행 날짜(YYYY-MM-DD)를 지정하여 실행합니다.

*예시*

     python main.py -date "2026-11-07"

날짜 유효성 검증 실패 예시

    python main.py -date "20260501"

    [입력 오류] 날짜 형식이 올바르지 않습니다.

    YYYY-MM-DD 형태로 입력해주세요. (예: 2026-05-01)

    usage: main.py [-h] -date DATE

**3. 결과물 확인 방법**

프로그램 실행이 완료되면 results/ 폴더에 실행 날짜/시간(타임스탬프) 기준 2개의 파일이 자동으로 생성됩니다.

### results/travel_data_YYYYMMDD_HHMMSS.json (원본 데이터 JSON)

- 1차 도시 추천 정보 (도시, 날씨, 축제, 추천 근거)

- Kakao Local API 맛집 검색 목록 (name, address, category, url, x, y)

- 실행 과정 중 발생한 오류 목록 (errors 배열)

### results/travel_report_YYYYMMDD_HHMMSS.md (최종 여행 리포트)

- 추천 지역 및 이유 요약

- 날씨 및 복장 팁

- 축제/행사 안내

- 추천 맛집 리스트

- 1일 추천 일정 코스 (오전/점심/오후/저녁)

#

### 3. 기능 목록

-   CLI 기반 입력 및 검증 (argparse)
    - 필수 인자 -date 입력 확인 및 YYYY-MM-DD 포맷 유효성 검사
    - API 키 미설정 시 즉시 예외 처리 및 설정 안내 가이드 출력

- LLM 기반 1차 여행지 추천 (JSON 출력)

  - 입력받은 시기에 가장 어울리는 국내 도시 1곳 선정

  - 해당 시기의 날씨 요약, 축제/행사 후보 1~3개, 추천 근거 제공

  - 파싱 실패 시 프롬프트를 보강하여 최대 2회까지 자동 재시도 로직 실행

- Kakao Local API 연동 맛집 검색

    - 1차 추천 도시 기준 맛집 5곳 검색 (place_name, address, category, place_url, x, y 수집)

    - 검색 결과가 없거나 API 호출에 실패해도 프로그램 중단 없이 데이터 없음 상태로 다음 단계 진행

- 최종 여행 리포트 생성 및 파일 저장 (Markdown & JSON)

    - 수집된 정보와 맛집 리스트를 통합하여 Markdown 형식의 리포트 및 1일 추천 코스 작성

    - 실행 결과를 results/travel_data_YYYYMMDD_HHMMSS.json 및 results/travel_report_YYYYMMDD_HHMMSS.md로 분리 저장

    - 파이프라인 진행 중 발생한 오류 목록(errors)을 내부적으로 기록하여 JSON 저장

#

### 4. 프롬프트 카테고리

1차 도시 추천 프롬프트 (JSON Output Prompt)

목적: 입력된 날짜를 바탕으로 도시, 날씨, 축제, 추천 근거를 엄격한 JSON 포맷으로 수집

대한민국 전문 여행 컨설턴트.
사용자가 입력한 여행 날짜: {date_str}

이 시기에 한국에서 여행하기 좋은 도시를 1곳 추천하고, 반드시 아래의 JSON 포맷으로만 응답.

설명이나 인사말 등 다른 텍스트는 절대 포함하지 말고 순수 JSON 문자열만 출력.


    {
     "recommended_city": "도시 이름 (예: 제주, 강릉, 경주)",
     "weather": "해당 시기의 일반적인 날씨 요약 문장",
     "events": "진행 예정인 대표 축제/행사 후보 1~3개",
     "reason": "해당 도시 추천 근거 2~4문장"
    }


2차 최종 리포트 생성 프롬프트 (Markdown Generation Prompt)
목적: 1차 추천 데이터와 Kakao Local API 맛집 검색 결과를 결합하여 가독성 높은 여행 리포트 작성

아래 가이드라인과 전달된 정보를 바탕으로 매력적인 Markdown 형식의 국내 여행 리포트를 작성.

[여행 기본 정보]
- 추천 지역: {city_info.recommended_city}
- 추천 이유: {city_info.reason}
- 날씨 요약: {city_info.weather}
- 축제/행사: {city_info.events}

[지역 맛집 정보]

{restaurant_text}

[리포트 작성 요구사항]
1. 제목: 여행 날짜와 추천 지역을 포함한 매력적인 제목 작성
2. 추천 지역 & 추천 이유 요약
3. 날씨 요약 및 여행 복장/주의사항 팁
4. 축제 및 행사 안내
5. 추천 맛집 리스트 (상호명, 주소, 카테고리 정리 / 없으면 '데이터 없음' 표기)
6. 1일 추천 여행 일정 (오전 / 점심 / 오후 / 저녁 코스 제안)

#

### 5. 프로젝트 구조

KDJ-A1-2/

    │
    ├── config.py             # API 키 로드 및 환경변수 유효성 검증
    ├── main.py               # CLI 엔트리포인트 및 전체 실행 흐름 제어
    ├── llm_service.py        # Gemini API 연동(도시 추천 JSON & 리포트 생성)
    ├── map_service.py        # Kakao Local API 연동 (맛집 검색)
    ├── utils.py              # 날짜 검증,JSON 정리,결과 파일 저장
    │
    ├── .env                  # API 키 보관 (보안용, Git 관리 제외)
    ├── .env.example          # API 키 설정 템플릿
    ├── .gitignore            # Git 관리 제외 대상 지정 (.env, results/
    ├── requirements.txt      # 프로젝트 의존성 라이브러리 목록
    └── README.md             # 프로젝트 안내서

#

### 6. API 키 보안 관리 조치

API 키 보안 관리

본 프로젝트는 API 키 유출을 방지하기 위해 아래와 같은 보안 수칙을 준수합니다.

● **.env 환경변수 관리**: 소스코드 내 API 키 하드코딩을 금지하고 `.env` 파일에 별도 보관합니다.

● **.gitignore 적용**: `.env` 파일 및 개인 결과물이 저장되는 `results/` 폴더는 Git 버전 관리에서 엄격히 제외됩니다.

● **키 유효성 검증**: 실행 시 필수 API 키 존재 여부를 확인하며, 미설정 시 안전하게 프로그램을 종료합니다.

1. 환경변수 파일(.env)을 통한 분리 관리

    - API 키를 소스코드(main.py, llm_service.py 등)에 하드코딩하지 않고, 외부 .env 파일에 변수로 저장하여 관리합니다.

    - python-dotenv 라이브러리를 사용해 실행 시점에만 환경변수를 로드합니다.

2. .gitignore 설정을 통한 Git 커밋 차단

    - .gitignore 파일에 .env 및 개인 데이터 저장 폴더(results/)를 등록하여 Git 버전 관리 대상에서 완전히 제외했습니다.

    - 실수로 git add . 명령을 실행하더라도 .env 파일이 저장소에 업로드되지 않도록 방지합니다.

3. 팀원 공유용 템플릿(.env.example) 제공

    - 실제 API 키 값은 제외하고, 어떤 키가 필요한지 구조만 보여주는 .env.example 템플릿 파일만 Git에 공유합니다.

    - 실행 시 API 키 누락 검증 (Exception Handling)

    - config.py의 validate_api_keys() 함수를 통해 프로그램 시작 시 API 키가 올바르게 설정되었는지 검증합니다.

    - 키가 설정되지 않은 경우 프로그램을 즉시 안전하게 종료하고 안내 메시지를 출력합니다.
