import grpc
from concurrent import futures
import os
import sys

# Add pb directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pb'))

import spec_pb2
import spec_pb2_grpc

from openweather.api.default_api import DefaultApi
from openweather.api_client import ApiClient
from openweather.configuration import Configuration


class WeatherAdvisoryService(spec_pb2_grpc.WeatherAdvisoryServicer):
    
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY')
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY environment variable not set")
        
        configuration = Configuration()
        api_client = ApiClient(configuration)
        self.api = DefaultApi(api_client)
    
    def GetAirQuality(self, request, context):
        try:
            city = request.city
            
            geocode_result = self.api.geo10_direct_get(
                q=city,
                appid=self.api_key,
                limit=1
            )
            
            if not geocode_result:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details(f"City '{city}' not found")
                return spec_pb2.AirQualityResponse()
            
            lat = geocode_result[0].lat
            lon = geocode_result[0].lon
            
            pollution_result = self.api.data25_air_pollution_get(
                lat=lat,
                lon=lon,
                appid=self.api_key
            )
            
            aqi = pollution_result.list[0].main.aqi
            
            aqi_descriptions = {
                1: ("Good", "Air quality is good"),
                2: ("Fair", "Air quality is fair"),
                3: ("Moderate", "Air quality is moderate"),
                4: ("Poor", "Air quality is poor"),
                5: ("Very Poor", "Air quality is very poor")
            }
            
            air_quality, message = aqi_descriptions.get(
                aqi, 
                ("Unknown", "Air quality index is unknown")
            )
            
            return spec_pb2.AirQualityResponse(
                city=city,
                air_quality=air_quality,
                message=message
            )
            
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error fetching air quality: {str(e)}")
            return spec_pb2.AirQualityResponse()
    
    def GetWeather(self, request, context):
        try:
            city = request.city
            
            weather_result = self.api.data25_weather_get(
                q=city,
                appid=self.api_key
            )
            
            temp_kelvin = weather_result.main.temp
            temp_celsius = temp_kelvin - 273.15
            
            description = weather_result.weather[0].description
            
            return spec_pb2.WeatherResponse(
                city=city,
                temperature=temp_celsius,
                description=description
            )
            
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error fetching weather: {str(e)}")
            return spec_pb2.WeatherResponse()
    
    def GetTravelRecommendation(self, request, context):
        try:
            city = request.city
            
            forecast_result = self.api.data25_forecast_get(
                q=city,
                appid=self.api_key
            )
            
            first_forecast = forecast_result.list[0]
            
            feels_like_kelvin = first_forecast.main.feels_like
            feels_like_celsius = feels_like_kelvin - 273.15
            
            if feels_like_celsius < 15:
                recommendation = "It's chilly, consider wearing a jacket"
            elif feels_like_celsius > 30:
                recommendation = "It's hot, consider wearing sunscreen"
            else:
                recommendation = "It's perfect, no need to bring an umbrella"
            
            return spec_pb2.TravelRecommendationResponse(
                city=city,
                recommendation=recommendation
            )
            
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error fetching travel recommendation: {str(e)}")
            return spec_pb2.TravelRecommendationResponse()


def serve():
    port = os.getenv('SERVER_PORT', '9999')
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    spec_pb2_grpc.add_WeatherAdvisoryServicer_to_server(
        WeatherAdvisoryService(), server
    )
    
    server.add_insecure_port(f'localhost:{port}')
    
    print(f"Server starting on localhost:{port}...")
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()