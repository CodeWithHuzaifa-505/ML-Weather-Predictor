"""Train and print the evaluation:  python train.py --city Taxila"""
import argparse

import pandas as pd

import data
import model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", default="Taxila")
    parser.add_argument("--years", type=int, default=10)
    args = parser.parse_args()

    place = data.find_city(args.city)
    print(f"Downloading {args.years} years of weather for {place['name']}...")
    bundle = model.train(data.history(place["latitude"], place["longitude"], args.years))

    print(f"Test period: {bundle['test_period']}")
    print(f"Temperature model: {bundle['temp_model'].name} | Rain model: {bundle['rain_model'].name}")
    for target, title in [("tmax", "Max temperature"), ("tmin", "Min temperature"), ("rain", "Rain")]:
        rows = {}
        for r in bundle["report"]:
            rows[f"+{r['horizon']}d model"] = r[target]["model"]
            rows[f"+{r['horizon']}d baseline"] = r[target]["baseline"]
        print(f"\n{title}\n{pd.DataFrame(rows).T.to_string()}")
    print("\nWeather condition accuracy (%)")
    print(pd.DataFrame({f"+{r['horizon']}d": r["sky"] for r in bundle["report"]}).T.to_string())


if __name__ == "__main__":
    main()
