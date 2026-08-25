import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

def validate_api_keys():
    """필수 API 키 존재 여부 검증"""
    errors = []
    if not GEMINI_API_KEY:
        errors.append("GEMINI_API_KEY가 .env 파일에 설정되어 있지 않습니다.")
    if not KAKAO_REST_API_KEY and not (NAVER_CLIENT_ID and NAVER_CLIENT_SECRET):
        errors.append("지도 API(KAKAO 또는 NAVER) 키가 설정되어 있지 않습니다.")

    if errors:
        for err in errors:
            print(f"❌ [보안/설정 오류] {err}")
        print("\n💡 .env.example 파일을 참조하여 .env 파일을 생성하고 API 키를 입력해주세요.")
        exit(1)