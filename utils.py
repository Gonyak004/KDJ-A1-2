import os
import json
import datetime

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