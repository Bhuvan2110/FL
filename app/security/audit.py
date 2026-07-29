import os
import logging
from pythonjsonlogger import jsonlogger
from datetime import datetime

class ForensicLogger:
    def __init__(self):
        self.logger = logging.getLogger('forensic')
        log_dir = "/tmp/flplatform"
        os.makedirs(log_dir, exist_ok=True)
        try:
            h = logging.FileHandler('/var/log/flplatform/forensic.log')
        except (PermissionError, FileNotFoundError, OSError):
            h = logging.FileHandler(os.path.join(log_dir, 'forensic.log'))
        h.setFormatter(jsonlogger.JsonFormatter())
        self.logger.addHandler(h)
        self.logger.setLevel(logging.INFO)

    def log_access_denied(self, user_id, ip, resource):
        self.logger.warning('zero_trust_denial', extra={'user': user_id, 'ip': ip, 'res': resource, 'ts': datetime.utcnow().isoformat()})
