import logging

logger = logging.getLogger(__name__)


class FinderService:
    def __init__(self, tsc_name_id: str):
        self.__tsc_name_id: str = tsc_name_id

        logger.info(f"[FinderService] Initialized with TSC ID: {tsc_name_id}")

    def __get_id_from_tsc_name_id(self, data: dict) -> int | None:
        logger.debug("[__get_id_from_tsc_name_id] Searching service center ID")

        departments = data.get("data", [])
        if not isinstance(departments, list):
            logger.warning("[__get_id_from_tsc_name_id] Unexpected departments response")
            return None

        for element in departments:
            if not isinstance(element, dict):
                continue
            name = element.get("name")
            if isinstance(name, str) and name.split()[-1:] == [self.__tsc_name_id]:
                try:
                    found_id = int(element["id"])
                except (KeyError, TypeError, ValueError):
                    logger.warning("[__get_id_from_tsc_name_id] Matching department has invalid ID")
                    continue
                logger.info(f"[__get_id_from_tsc_name_id] Found ID: {found_id}")
                return found_id

        logger.warning("[__get_id_from_tsc_name_id] No matching TSC ID found")
        return None

    def get_service_number(self, data: dict) -> int | None:
        logger.debug("[get_service_number] Called")
        result = self.__get_id_from_tsc_name_id(data=data)
        logger.debug(f"[get_service_number] Result: {result}")
        return result

