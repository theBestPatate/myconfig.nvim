"""The Python module demos/navigation.md talks about: flash, treesitter search
and the fzf pickers are all pointed at it."""

import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)


def initialize_database(connection_string, pool_size=10, timeout=30):
    """Create connection pool and run migrations."""
    if not connection_string.startswith("postgresql://"):
        raise ValueError("Only PostgreSQL is supported")

    engine = create_engine(connection_string, pool_size=pool_size)
    Session = sessionmaker(bind=engine)

    logger.info("Connected to %s", connection_string)
    return engine, Session


class DataProcessor:
    def __init__(self, batch_size=100):
        self.batch_size = batch_size
        self.processed = 0

    def transform(self, items):
        results = []
        for item in items:
            if item.is_valid():
                results.append(item.normalize())
        self.processed += len(results)
        return results


class CsvProcessor(DataProcessor):
    def transform(self, items):
        rows = (item.split(",") for item in items)
        return [row for row in rows if row]


def process_batch(processor, payload):
    results = processor.transform(payload)
    logger.info("processed %d items", len(results))
    return results
