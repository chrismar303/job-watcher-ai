from job_watcher.config import (
    SEARCH_API_KEY,
    LLM_API_KEY,
    DISCORD_WEBHOOK_URL,
)


def main() -> None:
    print("Starting JobWatcher AI...")
    print(f"Search API configured: {bool(SEARCH_API_KEY)}")
    print(f"LLM API configured: {bool(LLM_API_KEY)}")
    print(f"Discord configured: {bool(DISCORD_WEBHOOK_URL)}")


if __name__ == "__main__":
    main()