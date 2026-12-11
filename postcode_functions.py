"""Functions that interact with the Postcode API."""
import json
import requests as req

CACHE_FILE = "./postcode_cache.json"


def load_cache() -> dict:
    """Loads the cache from a file and converts it from JSON to a dictionary."""
    with open(CACHE_FILE, "a+", encoding="utf-8") as file:
        file.seek(0)
        try:
            cache = json.load(file)
        except json.JSONDecodeError:
            cache = {}
            json.dump(cache, file)
    return cache


def save_cache(cache: dict):
    """Saves the cache to a file as JSON"""
    # This function is used in Task 3, you can ignore it for now.
    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file, indent=2)


def validate_postcode(postcode: str) -> bool:
    '''Check if a postcode is real'''
    if not isinstance(postcode, str):
        raise TypeError("Function expects a string.")

    cache = load_cache()
    if cache.get(postcode):
        return cache[postcode]["valid"]

    validation_request = req.get(
        f"https://api.postcodes.io/postcodes/{postcode}/validate",
        timeout=(3, 10))
    if validation_request.ok:
        cache[postcode] = {"valid": validation_request.json().get("result")}
        save_cache(cache)
        return validation_request.json().get("result")
    raise req.RequestException("Unable to access API.")


def get_postcode_for_location(lat: float, long: float) -> str:
    '''Get a postcode given a long and lat location'''
    if not isinstance(lat, float) or not isinstance(long, float):
        raise TypeError("Function expects two floats.")

    postcode_from_location_req = req.get(
        f"https://api.postcodes.io/postcodes?lon={long}&lat={lat}",
        timeout=(3, 10))
    if postcode_from_location_req.ok:
        postcode_from_loc_json = postcode_from_location_req.json()
        if postcode_from_loc_json.get("result"):
            return postcode_from_loc_json.get("result")[0].get("postcode")
        raise ValueError("No relevant postcode found.")
    raise req.RequestException("Unable to access API.")


def get_postcode_completions(postcode_start: str) -> list[str]:
    '''Get a full postcode from a partial string'''
    if not isinstance(postcode_start, str):
        raise TypeError("Function expects a string.")

    cache = load_cache()
    if cache.get(postcode_start) and "completions" in cache[postcode_start]:
        return cache[postcode_start]["completions"]

    postcode_autofill_req = req.get(
        f"https://api.postcodes.io/postcodes/{postcode_start}/autocomplete?limit=5",
        timeout=(3, 10))

    if postcode_autofill_req.ok:
        postcode_autofill_json = postcode_autofill_req.json()
        if not cache.get(postcode_start):
            cache[postcode_start] = {
                "valid": False,
                "completions": postcode_autofill_json.get("result")}
        save_cache(cache)
        return postcode_autofill_json.get("result")
    raise req.RequestException("Unable to access API.")


def get_postcodes_details(postcodes: list[str]) -> dict:
    '''Get the details for a list of postcodes'''
    if not isinstance(postcodes, list):
        raise TypeError("Function expects a list of strings.")
    if not all(isinstance(postcode, str) for postcode in postcodes):
        raise TypeError("Function expects a list of strings.")

    postcode_details_req = req.post(
        "https://api.postcodes.io/postcodes",
        json={"postcodes": postcodes}, timeout=(3, 10)
    )
    if postcode_details_req.ok:
        postcode_details_json = postcode_details_req.json()
        return postcode_details_json.get("result")
    raise req.RequestException("Unable to access API.")
