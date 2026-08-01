from agent import chat
from tts import speak
from voice import LANGUAGES, listen


def choose_language() -> str:
    print("\nSelect voice language:")
    for i, name in enumerate(LANGUAGES.values(), 1):
        print(f"  {i}. {name}")
    choice = input("Choice: ").strip()
    names = list(LANGUAGES.values())
    for i, name in enumerate(names, 1):
        if choice == str(i) or choice.lower() == name.lower():
            return list(LANGUAGES.keys())[i - 1]
    print("Invalid choice, keeping English.")
    return "en"


def main():
    print("Simple AI Agent - Chat Interface\n")

    # language = choose_language()
    # voice_reply = True
    messages = []
    while True:
        print("\n1. Type a message")
        # print(f"2. Speak ({LANGUAGES[language]})")
        # print("3. Change voice language")
        # print(f"4. Voice reply (currently: {'On' if voice_reply else 'Off'})")
        # print("5. Quit")
        # choice = input("Choice: ").strip().lower()
        #
        # if choice in ("5", "quit", "exit", "q"):
        #     break
        # elif choice == "2":
        #     try:
        #         user_input = listen(language=language)
        #     except RuntimeError as e:
        #         print(f"Voice error: {e}")
        #         continue
        #     print(f"You (voice): {user_input}")
        # elif choice == "3":
        #     language = choose_language()
        #     continue
        # elif choice == "4":
        #     voice_reply = not voice_reply
        #     print(f"Voice reply {'enabled' if voice_reply else 'disabled'}.")
        #     continue
        # elif choice == "1":
        #     user_input = input("You: ").strip()
        #     if user_input.lower() in ("quit", "exit", "q"):
        #         break
        #     if not user_input:
        #         print("Empty message ignored.")
        #         continue
        # else:
        #     print("Invalid choice.")
        #     continue

        user_input = input("You: ").strip()
        messages.append({"role": "user", "content": user_input})
        reply = chat(messages)
        messages.append({"role": "assistant", "content": reply})

        print(f"AI: {reply}")
        # if voice_reply:
        #     speak(reply, language=language)


if __name__ == "__main__":
    main()
