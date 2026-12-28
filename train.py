"""Train and evaluate:  python train.py --city Taxila"""
import argparse

import pandas as pd

import model
import weather


def table(rows):
    return pd.DataFrame(rows).T.to_string()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", default="Taxila")
    parser.add_argument("--years", type=int, default=10)
    args = parser.parse_args()

    place = weather.find_city(args.city)
    print(f"Downloading {args.years} years of weather for {place['name']}...")
    data = weather.history(place, args.years)
    best, report = model.train(data)

    print(f"\nTest period: {report['test_period']}")
    print("\nNext-day temperature\n" + table(report["temp"]))
    print("\nNext-day rain\n" + table(report["rain"]))
    print(f"\nChosen on validation data: {best['temp'][0]} (temperature), {best['rain'][0]} (rain)")


if __name__ == "__main__":
    main()
