from emberlog import configure

logger = configure(
    level="INFO",
    renderer="plain",
    file="logs/plain.log",
    logger_name="plain_example",
)

logger.info("Plain output is active")
