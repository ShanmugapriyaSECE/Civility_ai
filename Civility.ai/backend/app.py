from main_pipeline import full_pipeline

def main():
    print("\n🔹 Civility.ai Moderation System 🔹")

    choice = input("\nChoose input type:\n1. Text\n2. Audio\nEnter choice (1/2): ")

    if choice == "1":
        user_text = input("\nEnter your text: ")
        result = full_pipeline("text", user_text)

    elif choice == "2":
        audio_path = input("\nEnter audio file path (e.g., sample.wav): ")
        result = full_pipeline("audio", audio_path)

    else:
        print("❌ Invalid choice")
        return

    print("\n✅ Processed Text:")
    print(result["processed_text"])

    print("\n🚨 Moderation Result:")
    for key, value in result["result"].items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()