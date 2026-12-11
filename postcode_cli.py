"""A CLI application for interacting with the Postcode API."""

from argparse import ArgumentParser
import requests as req
from postcode_functions import validate_postcode, get_postcode_completions


def set_args():
    '''Set up the CLI arguments'''
    parser = ArgumentParser()
    parser.add_argument("--mode", "-m", required=True,
                        choices=["validate", "complete"])
    parser.add_argument("postcode", type=str)
    arguments = parser.parse_args()

    if not isinstance(arguments.postcode, str):
        raise TypeError("Postcode must be a string.")
    return arguments


def check_postcode_validation(postcode):
    '''Check if the postcode can be validated or not'''
    validation = validate_postcode(postcode.upper())
    if validation:
        print(f"{postcode.upper()} is a valid postcode.")
    else:
        print(f"{postcode.upper()} is not a valid postcode.")


def complete_postcode(postcode):
    '''Check if the provided string can be completed into a postcode'''
    try:
        completions = get_postcode_completions(postcode.strip().upper())
        for code in completions:
            print(code)
    except (TypeError, req.RequestException):
        print(f"No matches for {postcode.strip().upper()}.")


def main():
    '''The main body of the program'''
    args = set_args()

    if args.mode == "validate":
        check_postcode_validation(args.postcode)
    else:
        complete_postcode(args.postcode)


if __name__ == "__main__":
    main()
