from __future__ import annotations

import threading
import time
from pathlib import Path

try:
    from playsound import playsound
except Exception:  # pragma: no cover
    playsound = None


class AlertManager:
    def __init__(self, sound_path: str = "assets/alert.mp3", cooldown_seconds: float = 2.0) -> None:
        self.sound_path = Path(sound_path)
        self.cooldown_seconds = cooldown_seconds
        self._last_alert_by_track: dict[int, float] = {}

    def should_alert(self, track_id: int) -> bool:
        now = time.time()
        last = self._last_alert_by_track.get(track_id, 0.0)
        if now - last >= self.cooldown_seconds:
            self._last_alert_by_track[track_id] = now
            return True
        return False

    def trigger_alert(self) -> None:
        print("[WARNING] Restricted zone intrusion detected")
        if playsound is not None and self.sound_path.exists():
            threading.Thread(target=self._play_sound, daemon=True).start()

    def _play_sound(self) -> None:
        try:
            playsound(str(self.sound_path))
        except Exception as exc:  # pragma: no cover
            print(f"[WARNING] Could not play alert sound: {exc}")
