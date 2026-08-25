import json
import google.generativeai as genai
from config import GEMINI_API_KEY
from utils import clean_json_string

# Gemini API 설정
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-3.6-flash")


def get_city_recommendation(date_str: str) -> tuple[dict, str | None]:
    """
    사용자가 입력한 날짜를 바탕으로 추천 도시, 날씨, 행사, 추천 근거를 JSON으로 받아옵니다.
    JSON 파싱 실패 시 최대 2회까지 시도합니다.
    """
    prompt = f"""
    당신은 대한민국 전문 여행 컨설턴트입니다.
    사용자가 입력한 여행 날짜: {date_str}

    이 시기에 한국에서 여행하기 좋은 도시를 1곳 추천하고, 반드시 아래의 JSON 포맷으로만 응답해주세요.
    설명이나 인사말 등 다른 텍스트는 절대 포함하지 말고 순수 JSON 문자열만 출력해야 합니다.

    {{
      "recommended_city": "도시 이름 (예: 제주, 강릉, 경주)",
      "weather": "해당 시기의 일반적인 날씨 요약 문장",
      "events": "진행 예정인 대표 축제/행사 후보 1~3개",
      "reason": "해당 도시 추천 근거 2~4문장"
    }}
    """

    error_msg = None

    for attempt in range(2):
        try:
            # 2차 시도 시 유효한 JSON 출력을 재강조
            if attempt == 1:
                prompt += "\n\n[주의] 이전 응답이 유효한 JSON 포맷이 아니었습니다. 마크다운 기호 없이 순수한 JSON 포맷으로만 응답해주세요."

            response = model.generate_content(prompt)

            # utils.py의 clean_json_string 함수로 마크다운 펜스 제거 및 텍스트 정돈
            cleaned_text = clean_json_string(response.text)
            data = json.loads(cleaned_text)

            # 필수 스키마 키 검증
            required_keys = ["recommended_city", "weather", "events", "reason"]
            if all(k in data for k in required_keys):
                return data, None
            else:
                raise ValueError("응답 JSON에 필수 키가 누락되었습니다.")

        except Exception as e:
            error_msg = f"LLM 1차 추천 JSON 파싱 실패 (시도 {attempt + 1}/2): {str(e)}"

    # 2회 모두 실패한 경우 기본값(Fallback) 반환
    fallback_data = {
        "recommended_city": "제주",
        "weather": "날씨 정보를 불러오지 못했습니다.",
        "events": "행사 정보를 불러오지 못했습니다.",
        "reason": "LLM 추천 응답 파싱에 실패하여 제공되는 기본 추천 지역입니다."
    }
    return fallback_data, error_msg


def generate_final_report(city_info: dict, restaurants: list) -> str:
    """
    1차 도시 추천 정보와 지도 API 검색 결과(맛집 리스트)를 결합하여
    최종 Markdown 여행 리포트를 생성합니다.
    """
    # 맛집 리스트 텍스트 구성 (0건 처리 포함)
    if not restaurants:
        restaurant_text = "데이터 없음 (검색 결과가 없거나 API 호출에 실패했습니다.)"
    else:
        restaurant_text = json.dumps(restaurants, ensure_ascii=False, indent=2)

    prompt = f"""
    아래 가이드라인과 전달된 정보를 바탕으로 매력적인 Markdown 형식의 국내 여행 리포트를 작성해주세요.

    [여행 기본 정보]
    - 추천 지역: {city_info.get('recommended_city', '정보 없음')}
    - 추천 이유: {city_info.get('reason', '정보 없음')}
    - 날씨 요약: {city_info.get('weather', '정보 없음')}
    - 축제/행사: {city_info.get('events', '정보 없음')}

    [지역 맛집 정보]
    {restaurant_text}

    [리포트 작성 요구사항]
    1. 제목: 여행 날짜와 추천 지역을 포함한 매력적인 제목 작성
    2. 추천 지역 & 추천 이유 요약
    3. 날씨 요약 및 여행 복장/주의사항 팁
    4. 축제 및 행사 안내
    5. 추천 맛집 리스트 (맛집 데이터가 있으면 상호명, 주소, 카테고리 등을 가독성 있게 정리하고, '데이터 없음'이면 그대로 표기)
    6. 1일 추천 여행 일정 (오전 / 점심 / 오후 / 저녁 코스로 나누어 구체적인 동선 제안)
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"# 여행 리포트 생성 실패\n\n리포트를 생성하는 과정에서 오류가 발생했습니다: {str(e)}"