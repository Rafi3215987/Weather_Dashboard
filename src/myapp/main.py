import asyncio
from dashboard import WeatherDashboard


async def main():

    dashboard = WeatherDashboard()

    cities = await dashboard.geocode_all()

    for city in cities:
        print(city)

    await dashboard.api.close()


if __name__ == "__main__":
    asyncio.run(main())