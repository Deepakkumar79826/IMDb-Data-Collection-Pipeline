from src.config import ensure_directories
from src.pipeline import run_pipeline


if __name__ == "__main__":
    ensure_directories()

    try:
        summary = run_pipeline()

        print("\n" + "=" * 70)
        print("FINAL SUMMARY")
        print("=" * 70)

        for key, value in summary.items():
            print(f"{key}: {value}")

    except Exception as exc:
        print("\nPIPELINE FAILED")
        print(f"Reason: {exc}")
        raise
