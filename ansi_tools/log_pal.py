def log_it(data: object) -> None:
    from datetime import datetime
    from zoneinfo import ZoneInfo

    with open("log.tx", "a") as file:
        _yup = file.write(
            f"{str(data)} : {type(data)} : {datetime.now(tz=ZoneInfo('America/Denver'))} \n"
        )


def clear_log() -> None:
    with open("log.tx", "w") as file:
        _yup = file.write("")
