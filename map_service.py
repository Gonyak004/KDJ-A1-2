import requests
from config import KAKAO_REST_API_KEY

def search_restaurants(city_name: str) -> tuple[list, str | None]:
    """Kakao Local API를 활용한 맛집 검색"""
    if not KAKAO_REST_API_KEY:
        return [], "Kakao REST API 키가 설정되지 않았습니다."

    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    params = {
        "query": f"{city_name} 맛집",
        "size": 5
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        documents = data.get("documents", [])
        if not documents:
            return [], None  # 데이터가 0건인 경우 (정상 처리)

        restaurants = []
        for item in documents:
            restaurants.append({
                "name": item.get("place_name"),
                "address": item.get("road_address_name") or item.get("address_name"),
                "category": item.get("category_name"),
                "url": item.get("place_url"),
                "x": float(item.get("x")) if item.get("x") else None,
                "y": float(item.get("y")) if item.get("y") else None
            })
        return restaurants, None

    except requests.exceptions.RequestException as e:
        error_log = f"지도 API 맛집 검색 실패: {str(e)}"
        return [], error_log