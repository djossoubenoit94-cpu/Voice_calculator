"""Descriptive statistics for a list of numeric values."""
import statistics


def summarize(values) -> dict:
    numbers = [float(str(value).strip().replace(",", ".")) for value in values if str(value).strip()]
    if not numbers:
        raise ValueError("Saisissez au moins un nombre.")
    if any(not __import__("math").isfinite(x) for x in numbers):
        raise ValueError("Tous les nombres doivent être finis.")
    return {"count": len(numbers), "mean": statistics.mean(numbers), "median": statistics.median(numbers),
            "min": min(numbers), "max": max(numbers), "range": max(numbers) - min(numbers),
            "variance": statistics.pvariance(numbers), "stddev": statistics.pstdev(numbers)}


def parse_values(text: str) -> list[float]:
    return [float(part.strip().replace(",", ".")) for part in text.replace(";", " ").split() if part.strip()] if ";" in text else [float(part.strip().replace(",", ".")) for part in text.split(",") if part.strip()]
