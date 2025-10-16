from openweather.api.default_api import DefaultApi
from openweather.api_client import ApiClient
from openweather.configuration import Configuration

# Your API key
API_KEY = "30cb23cbd9f9b0393050cf4b2ef2927a"  # Replace with your actual key

# Create API client
configuration = Configuration()
api_client = ApiClient(configuration)
api = DefaultApi(api_client)

try:
    # Test 1: Geocoding
    print("Testing Geocoding API...")
    geocode_result = api.geo10_direct_get(q="London", appid=API_KEY, limit=1)
    print(f"✅ Geocoding works! London coordinates: {geocode_result}")
    
    # Test 2: Weather
    print("\nTesting Weather API...")
    weather_result = api.data25_weather_get(q="London", appid=API_KEY)
    print(f"✅ Weather works! Temperature: {weather_result}")
    
    print("\n✅✅ SDK is fully working!")
    
except Exception as e:
    print(f"❌ Error: {e}")