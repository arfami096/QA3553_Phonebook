import logging


def get_logger(name=__name__):
  logger = logging.getLogger(name)
  if not logger.handlers:
    logger.setLevel(logging.INFO)

    # Configure readable format: timestamp, log level, logger name, and message
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Add StreamHandler to output logs to stream (stderr/stdout)
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    # Disable propagation to root logger to avoid duplicate entries
    logger.propagate = False

  return logger

# Logging
# Configure shared logger so key steps (page navigation, clicks, input) appear in console and reports.