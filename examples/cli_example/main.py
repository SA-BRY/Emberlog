from emberlog import configure


logger = configure(
    level="DEBUG",
    renderer="rich",
    theme="default",
    file="logs/app.log",
    logger_name="cli_example",
)


def main():
    logger.debug("Starting application")
    logger.info("Application is running")
    logger.warning("This is a warning")
    logger.error("Something went wrong")

    try:
        result = 10 / 0
    except ZeroDivisionError:
        logger.exception("Calculation failed")


if __name__ == "__main__":
    main()
