import requests
import os
import logging


logger = logging.getLogger("Survey Generator API")
logger.info("auth_api  | Starting API service...")



def is_ip_whitelisted(base_url: str, ip_address: str) -> bool:
    """
    Call the /ip-access endpoint for a given IP address and return isAllowed
    """
    if os.getenv("APP_ENV") != "prod":
        return True

    endpoint = "api/IKayanAdminPanel/kayanai-ping"
    params = {"ipAddress": ip_address}
    try:
        logger.info(f"is_ip_whitelisted | Calling endpoint: {base_url}{endpoint} | IP={ip_address}")

        response = requests.get(f"{base_url}{endpoint}", params=params)
        response.raise_for_status()

        data = response.json().get("Data", {})
        is_allowed = data.get("isAllowed", True)

        logger.info(f"is_ip_whitelisted | API response isAllowed={is_allowed}")
        return is_allowed

    except Exception as e:
        logger.error(f"is_ip_whitelisted | ERROR while calling IP check API: {str(e)}")
        return True