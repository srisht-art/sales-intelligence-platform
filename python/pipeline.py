import json
import logging

from .config import OUTPUT_FILE
from .extract import extract_source_frames
from .clean import clean_frames
from .validate import validate_frames
from .transform import transform_dashboard_payload


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger(__name__)


def run_pipeline():
    LOGGER.info("Starting source extraction")
    frames = extract_source_frames()
    LOGGER.info("Starting data cleaning")
    cleaned = clean_frames(frames)
    LOGGER.info("Starting validation")
    validate_frames(cleaned)
    LOGGER.info("Starting transformation")
    payload = transform_dashboard_payload(cleaned)
    OUTPUT_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    LOGGER.info("Pipeline complete: %s", OUTPUT_FILE)
    return payload


if __name__ == "__main__":
    run_pipeline()
