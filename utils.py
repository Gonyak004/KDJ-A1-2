import os
import json
import datetime
import re

CACHE_DIR = "results/cache"

def get_cached_result(date_str: str) -> dict | None:
    cache_path = os.path.join(CACHE_DIR, f"cache_{date_str.replace('-', '')}.json")
    if os.path.exists(cache_path):
        print(f"⚡ [캐시 히트] '{date_str}'에 대한 기존 생성 결과를 재사용합니다.")
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def save_cache_result(date_str: str, data: dict):
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = os.path.join(CACHE_DIR, f"cache_{date_str.replace('-', '')}.json")
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def normalize_city_name(city_raw: str) -> str:
    """
    예: '제주 특별자치도' -> '제주', '강원도 속초시' -> '속초', '전북 전주시' -> '전주'
    """
    # 1. 수식어 및 도 단위 명칭 제거
    cleaned = re.sub(r'(특별자치도|광역시|특별시|도|시|군|구)', '', city_raw)
    cleaned = re.sub(r'(충청북도|충청남도|전라북도|전라남도|경상북도|경상남도|강원도|경기도)', '', cleaned)
    
    # 2. 공백 제거 및 핵심 지명만 추출
    cleaned = cleaned.strip()
    
    # 예외 보정 (모호한 행정구역 처리)
    if "제주" in city_raw:
        return "제주"
        
    return cleaned if cleaned else city_raw

def validate_date(date_str: str) -> bool:
    """YYYY-MM-DD 형식의 날짜 문자열 검증"""
    try:
        datetime.datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def clean_json_string(raw_text: str) -> str:
    """LLM 응답 텍스트에서 Markdown 코드가 포함되어 있을 경우 JSON만 추출"""
    text = raw_text.strip()
    if text.startswith("```"):
        # ```json 및 ``` 제거
        lines = text.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text

def save_results(raw_data: dict, report_md: str) -> tuple[str, str]:
    """results/ 폴더 생성 및 JSON/Markdown 결과 파일 저장"""
    os.makedirs("results", exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = f"results/travel_data_{timestamp}.json"
    md_path = f"results/travel_report_{timestamp}.md"

    # 원본 JSON 저장
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)

    # 마크다운 리포트 저장
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report_md)

    return json_path, md_path
