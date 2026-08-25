import argparse
import sys
from config import validate_api_keys
from llm_service import get_city_recommendation, generate_final_report
from map_service import search_restaurants
from utils import validate_date, save_results

def parse_args():
    """CLI 인자 파싱 및 입력 날짜 검증"""
    parser = argparse.ArgumentParser(
        description="LLM 및 지도 API 기반 국내 여행지 추천 CLI 프로그램"
    )
    parser.add_argument(
        "-date", "--date", 
        required=True, 
        help="여행 입력 날짜 (형식: YYYY-MM-DD)"
    )
    args = parser.parse_args()

    # 날짜 유효성 검증
    if not validate_date(args.date):
        print("❌ [입력 오류] 날짜 형식이 올바르지 않습니다.")
        print("💡 YYYY-MM-DD 형태로 입력해주세요. (예: 2026-05-01)")
        parser.print_usage()
        sys.exit(1)

    return args.date

def main():
    # 0. API 키 설정 검증
    validate_api_keys()
    
    # 1. CLI 날짜 인자 수집
    travel_date = parse_args()
    error_logs = []
    
    print(f"\n🚀 [1/4] '{travel_date}' 기준 여행지 추천 요청 중 (LLM API)...")
    city_info, err = get_city_recommendation(travel_date)
    if err:
        error_logs.append(err)
        print(f"⚠️ {err}")

    recommended_city = city_info.get("recommended_city", "제주")
    print(f"✨ 추천 도시: {recommended_city}")

    # 2. 맛집 검색
    print(f"\n🔍 [2/4] '{recommended_city}' 지역 맛집 검색 중 (Kakao Local API)...")
    restaurants, err = search_restaurants(recommended_city)
    if err:
        error_logs.append(err)
        print(f"⚠️ {err}")
    
    if not restaurants:
        print("ℹ️ 맛집 검색 결과가 없습니다. (데이터 없음 상태로 리포트 생성을 진행합니다.)")
    else:
        print(f"🍽️ 맛집 {len(restaurants)}곳 검색 완료!")

    # 3. 최종 여행 리포트 생성
    print("\n📝 [3/4] 최종 여행 리포트 생성 중 (Markdown)...")
    markdown_report = generate_final_report(city_info, restaurants)

    # 4. 결과 저장
    print("\n💾 [4/4] 결과 데이터 파일 저장 중...")
    raw_data = {
        "input_date": travel_date,
        "recommendation": city_info,
        "restaurants": restaurants if restaurants else "데이터 없음",
        "errors": error_logs
    }

    # utils.py의 save_results 함수 호출
    json_path, md_path = save_results(raw_data, markdown_report)

    print("\n" + "="*50)
    print("✅ 모든 작업이 완료되었습니다!")
    print(f"📄 원본 데이터 JSON : {json_path}")
    print(f"📄 최종 여행 리포트 : {md_path}")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()