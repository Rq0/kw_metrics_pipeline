import json
from unittest.mock import MagicMock, patch
from datetime import datetime, timezone

from consumer import Consumer

def test_process_message_logged():
    fake_event_logger = MagicMock()
    fake_service_logger = MagicMock()
    fake_get_pv = MagicMock(return_value=1.5)

    test_message = {
        "timestamp_unix": int(datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc).timestamp() * 1000),
        "consumption_kw": 0.5
    }

    message_mock = MagicMock()
    message_mock.body.decode.return_value = json.dumps(test_message)

    with patch("consumer.event_logger", fake_event_logger), \
         patch("consumer.service_logger", fake_service_logger):

        consumer = Consumer(get_pv_value_kw=fake_get_pv)
        consumer.process_message(message_mock)

        fake_event_logger.info.assert_called_once()
        logged_json = json.loads(fake_event_logger.info.call_args[0][0])
        assert logged_json["pv_kw"] == 1.5
        assert logged_json["net_kw"] == 1.5 - 0.5
