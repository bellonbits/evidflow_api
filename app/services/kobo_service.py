import httpx
from fastapi import HTTPException
from app.config import settings

class KoboService:
    def __init__(self):
        self.api_url = settings.KOBO_API_URL
        self.api_token = settings.KOBO_API_TOKEN
        self.headers = {
            "Authorization": f"Token {self.api_token}",
            "Content-Type": "application/json"
        }
    
    async def fetch_submissions(self, form_id: str, limit: int = 100):
        if not self.api_token or not self.api_url:
            raise HTTPException(400, "Kobo API not configured")
        
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.api_url}/api/v2/assets/{form_id}/data"
                response = await client.get(url, headers=self.headers, params={"limit": limit})
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(500, f"Error fetching Kobo data: {str(e)}")
    
    async def get_forms(self):
        if not self.api_token or not self.api_url:
            raise HTTPException(400, "Kobo API not configured")
        
        try:
            async with httpx.AsyncClient() as client:
                url = f"{self.api_url}/api/v2/assets"
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            raise HTTPException(500, f"Error fetching Kobo forms: {str(e)}")

kobo_service = KoboService()