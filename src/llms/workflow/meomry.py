import logging
import time

logger = logging.getLogger("Survey Generator API")


class TTLMemorySaver:
    def __init__(self, base_memory, ttl_hours=24):
        logger.info("lang_flow | [CALL] TTLMemorySaver.__init__()")
        self.base = base_memory
        self.ttl_seconds = ttl_hours * 3600

    def _is_expired(self, checkpoint):
        expired = (
                not checkpoint
                or "timestamp" not in checkpoint
                or (time.time() - checkpoint["timestamp"]) > self.ttl_seconds
        )
        logger.info(f"lang_flow | TTLMemorySaver._is_expired() = {expired}")
        return expired

    def get(self, config, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.get()")
        data = self.base.get(config, *args, **kwargs)
        if not data or self._is_expired(data):
            logger.info("lang_flow | TTLMemorySaver.get(): expired → deleting")
            self.base.delete(config)
            return None
        return data

    def put(self, config, checkpoint, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.put()")
        checkpoint["timestamp"] = time.time()
        return self.base.put(config, checkpoint, *args, **kwargs)

    def get_tuple(self, config, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.get_tuple()")
        data = self.base.get_tuple(config, *args, **kwargs)

        if not data:
            return None

        if isinstance(data, tuple):
            checkpoint = data[0]
            if checkpoint and self._is_expired(checkpoint):
                logger.info("lang_flow | get_tuple(): expired checkpoint → deleting thread")
                self.base.delete_thread(config['configurable']['thread_id'])
                return None

        return data

    def delete(self, config, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.delete()")
        return self.base.delete_thread(config['configurable']['thread_id'])

    def put_writes(self, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.put_writes()")
        return self.base.put_writes(*args, **kwargs)

    def get_next_version(self, *args, **kwargs):
        logger.info("lang_flow | [CALL] TTLMemorySaver.get_next_version()")
        return self.base.get_next_version(*args, **kwargs)