from __future__ import annotations

from math import hypot


class CentroidTracker:
    def __init__(self, max_disappeared: int = 20, distance_threshold: float = 80.0) -> None:
        self.next_object_id = 0
        self.objects: dict[int, tuple[int, int, int, int]] = {}
        self.centroids: dict[int, tuple[int, int]] = {}
        self.disappeared: dict[int, int] = {}
        self.max_disappeared = max_disappeared
        self.distance_threshold = distance_threshold

    @staticmethod
    def _centroid(box: tuple[int, int, int, int]) -> tuple[int, int]:
        x1, y1, x2, y2 = box
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    def _register(self, box: tuple[int, int, int, int]) -> None:
        object_id = self.next_object_id
        self.objects[object_id] = box
        self.centroids[object_id] = self._centroid(box)
        self.disappeared[object_id] = 0
        self.next_object_id += 1

    def _deregister(self, object_id: int) -> None:
        self.objects.pop(object_id, None)
        self.centroids.pop(object_id, None)
        self.disappeared.pop(object_id, None)

    def update(self, rects: list[tuple[int, int, int, int]]) -> dict[int, tuple[int, int, int, int]]:
        if not rects:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self._deregister(object_id)
            return dict(self.objects)

        if not self.objects:
            for rect in rects:
                self._register(rect)
            return dict(self.objects)

        input_centroids = [self._centroid(rect) for rect in rects]
        unmatched_objects = set(self.objects.keys())
        unmatched_rects = set(range(len(rects)))
        matches: list[tuple[int, int]] = []

        for object_id, old_centroid in list(self.centroids.items()):
            best_idx = None
            best_dist = None
            for idx, new_centroid in enumerate(input_centroids):
                if idx not in unmatched_rects:
                    continue
                dist = hypot(old_centroid[0] - new_centroid[0], old_centroid[1] - new_centroid[1])
                if best_dist is None or dist < best_dist:
                    best_dist = dist
                    best_idx = idx
            if best_idx is not None and best_dist is not None and best_dist <= self.distance_threshold:
                matches.append((object_id, best_idx))
                unmatched_objects.discard(object_id)
                unmatched_rects.discard(best_idx)

        for object_id, rect_idx in matches:
            self.objects[object_id] = rects[rect_idx]
            self.centroids[object_id] = input_centroids[rect_idx]
            self.disappeared[object_id] = 0

        for object_id in unmatched_objects:
            self.disappeared[object_id] += 1
            if self.disappeared[object_id] > self.max_disappeared:
                self._deregister(object_id)

        for rect_idx in unmatched_rects:
            self._register(rects[rect_idx])

        return dict(self.objects)
