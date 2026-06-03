from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

_ACTIVITIES_URL = "https://www.strava.com/api/v3/athlete/activities"
_STREAMS_URL = "https://www.strava.com/api/v3/activities/{id}/streams"
_MAX_THREADS = 4
_PER_PAGE = 200
_STREAM_KEYS = "latlng,altitude,time,distance"


def _fetch_page(token: str, page: int, after: int | None, before: int | None) -> list[dict]:
    headers = {"Authorization": f"Bearer {token}"}
    params: dict[str, int] = {"per_page": _PER_PAGE, "page": page}
    if after is not None:
        params["after"] = after
    if before is not None:
        params["before"] = before
    resp = requests.get(_ACTIVITIES_URL, headers=headers, params=params)
    if resp.status_code != 200:
        raise RuntimeError(f"Strava API error {resp.status_code}: {resp.text}")
    return resp.json()


def fetch_activities(token: str, after: int | None, before: int | None) -> list[dict]:
    """Fetch all activity pages in parallel batches. Returns raw activity dicts."""
    all_activities: list[dict] = []
    page = 1

    while True:
        with ThreadPoolExecutor(max_workers=_MAX_THREADS) as executor:
            page_range = range(page, page + _MAX_THREADS)
            futures = {p: executor.submit(_fetch_page, token, p, after, before) for p in page_range}
            batch = {p: futures[p].result() for p in page_range}

        done = False
        for p in page_range:
            if not batch[p]:
                done = True
                break
            all_activities.extend(batch[p])

        if done:
            break
        page += _MAX_THREADS

    return all_activities


def _fetch_single_streams(token: str, activity_id: int) -> tuple[int, dict]:
    url = _STREAMS_URL.format(id=activity_id)
    headers = {"Authorization": f"Bearer {token}"}
    params = {"keys": _STREAM_KEYS, "key_by_type": "true"}
    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code != 200:
        raise RuntimeError(f"Streams error for {activity_id}: {resp.status_code}")
    return activity_id, resp.json()


def fetch_gps_streams(token: str, activity_ids: list[int]) -> dict[int, dict]:
    """Fetch GPS streams for multiple activities in parallel.

    Returns dict mapping activity_id -> streams data dict with keys:
    latlng, altitude, time, distance.
    """
    results: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=_MAX_THREADS) as executor:
        futures = {executor.submit(_fetch_single_streams, token, aid): aid for aid in activity_ids}
        for future in as_completed(futures):
            activity_id, streams = future.result()
            results[activity_id] = streams
    return results
