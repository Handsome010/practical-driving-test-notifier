from typing import Optional, List
import logging
from src.shared.dto import ResponseFilterData

logger = logging.getLogger(__name__)

class FinderService:
    def __init__(self, tsc_name_id: str):
        self.__tsc_name_id: str = tsc_name_id
        self.count_date_available = 0
        self.data: Optional[List[dict]] = None

        logger.info(f"[FinderService] Initialized with TSC ID: {tsc_name_id}")

    def __get_id_from_tsc_name_id(self, data: dict) -> int:
        """
        :param data:dict Get data from MVC API
        :return: int department id
        """
        logger.debug(f"[__get_id_from_tsc_name_id] Searching ID in data: {data}")

        try:
            for element in data.get("data", []):
                name = element.get("name")
                if name and name.split(" ")[-1] == self.__tsc_name_id:
                    found_id = int(element.get("id"))
                    logger.info(f"[__get_id_from_tsc_name_id] Found ID: {found_id}")
                    return found_id

            logger.warning("[__get_id_from_tsc_name_id] No matching TSC ID found")
            return -1

        except Exception as e:
            logger.error(f"[__get_id_from_tsc_name_id] Error: {e}")
            return -1

    def get_service_number(self, data):
        logger.debug("[get_service_number] Called")
        result = self.__get_id_from_tsc_name_id(data=data)
        logger.debug(f"[get_service_number] Result: {result}")
        return result

    def filter_data_from_departament(self, data: dict) -> ResponseFilterData:
        """
        :param data:dict Get data from MVC API
        :return: ResponseFilterData
        """

        logger.debug(f"[filter_data_from_departament] Raw incoming data: {data}")

        try:
            data = data.get("data", {"date": []})
        except:
            pass
        logger.debug(f"[filter_data_from_departament] Extracted data list: {data}")

        previous_count = self.count_date_available
        try:
            current_count = len(data)
        except:
            logger.warning("Nonetype has no len")

        logger.debug(f"[filter_data_from_departament] Previous count: {previous_count}")
        logger.debug(f"[filter_data_from_departament] Current count: {current_count}")

        if current_count == previous_count:
            logger.info("[filter_data_from_departament] Count unchanged → returning empty model")
            return ResponseFilterData()

        reason = "Increase" if current_count > previous_count else "Decrease"
        total_crease = current_count - previous_count

        logger.info(
            f"[filter_data_from_departament] Change detected → Reason: {reason}, Diff: {total_crease}"
        )

        model = ResponseFilterData(
            reason=reason,
            count_date_available=current_count,
            date_available=data,
            total_crease=total_crease
        )

        logger.debug(
            f"[filter_data_from_departament] Built ResponseFilterData: {model.model_dump()}"
        )

        self.count_date_available = current_count

        return model

    def get_service_tsc(self) -> str:
        logger.debug(f"[get_service_tsc] Returning TSC ID: {self.__tsc_name_id}")
        return self.__tsc_name_id





