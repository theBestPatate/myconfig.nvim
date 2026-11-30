"""Treesitter text-object playground: one structure of each kind per section
of demos/text_objects.md. Nothing here needs to run."""


def greet(name, greeting="Hello"):
    message = f"{greeting}, {name}!"
    print(message)
    return message


def farewell(name):
    print(f"Goodbye, {name}!")


class Animal:
    species = "unknown"

    def __init__(self, name):
        self.name = name

    def speak(self):
        raise NotImplementedError


class Dog(Animal):
    def speak(self):
        return f"{self.name} says woof!"


def categorize(score):
    if score >= 90:
        grade = "A"
        label = "Excellent"
    elif score >= 70:
        grade = "B"
        label = "Good"
    else:
        grade = "F"
        label = "Failing"
    return grade, label


def process_items(items):
    results = []
    for item in items:
        cleaned = item.strip()
        if cleaned:
            results.append(cleaned.upper())
    return results


def count_down(n):
    while n > 0:
        print(n)
        n -= 1
    print("Done!")


def heavy_task():
    with open("data.txt") as f:
        lines = f.readlines()
        for line in lines:
            process(line)

    try:
        finalize()
    except RuntimeError as e:
        handle(e)
    finally:
        cleanup()


output = sorted(filter(lambda x: x > 0, raw_data), key=lambda x: -x)

print(repr(output))

result = max(len(output), len(raw_data))

nested = func(arg1, (nested + 1), arg3)
data = {"key": [1, 2, "three"]}


def helper_one():
    x = 1
    return x


def helper_two():
    y = 2
    return y


def main():
    a = helper_one()
    b = helper_two()
    print(a + b)


def connect(host, port, user, password, timeout=30):
    pass


connect("db.local", 5432, "admin", "secret", timeout=10)
