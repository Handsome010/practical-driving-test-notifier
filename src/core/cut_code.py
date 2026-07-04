if data == "Unauthorized":
    logger.warning("Unauthorized – re-auth needed")

    try:
        await self.authentificate()
        time.sleep(10)
    except SessionAuthentificateExeception:
        logger.info("Session already authenticated")
    finally:
        self.__cabinet_queue()
else:
    result = self.finder_service.filter_data_from_departament(data=data)
    if result.reason is None:
        logger.info("Result is None")
    elif result.reason == "Increase":
        logger.info("Detected increase in tickets")
        msg = messages.increate_message.format(
            total_crease=result.total_crease,
            count_date_available=result.count_date_available,
            service_center_number=str(self.finder_service.get_service_tsc()),
            actual_data=result.actual_data,
        )
        await self.telegram_bot.send_notificate(
            message=msg
        )

        if self.audio_service is not None:
            self.audio_service.resume_music()

    elif result.reason == "Decrease":
        logger.info("Detected decrease in tickets")

        await self.telegram_bot.send_notificate(
            message=messages.decreate_message.format(
                total_crease=abs(result.total_crease),
                count_date_available=result.count_date_available,
                actual_data=result.actual_data,
                service_center_number=str(self.finder_service.get_service_tsc()),
            )
        )
