interface Greeter {
  greet(): string
}

class EnglishGreeter implements Greeter {
  greet(): string {
    return "hello"
  }
}

class FrenchGreeter implements Greeter {
  greet(): string {
    return "bonjour"
  }
}

type Language = "en" | "fr"

function makeGreeter(language: Language): Greeter {
  if (language === "fr") {
    return new FrenchGreeter()
  }
  return new EnglishGreeter()
}

function shout(text: string): string {
  return text.toUpperCase() + "!"
}

function repeat(text: string, times: number): string {
  const parts: string[] = []
  for (let i = 0; i < times; i++) {
    parts.push(text)
  }
  return parts.join(" ")
}

export function greetingLine(language: Language, name: string): string {
  const greeter = makeGreeter(language)
  return shout(repeat(greeter.greet(), 1)) + " " + name
}

export function welcome(g: Greeter): string {
  return greetingLine("en", shout(g.greet()))
}
