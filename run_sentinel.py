import argparse
import runpy


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentinel launcher")
    parser.add_argument(
        "--app",
        choices=["main", "v44", "txt", "legacy-main", "legacy-v44", "legacy-txt"],
        default="main",
        help=(
            "Pilih entry app: main (default), v44, txt. "
            "Gunakan legacy-* untuk jalur file lama."
        ),
    )
    args = parser.parse_args()

    target = {
        "main": "app_main.py",
        "v44": "app_v44.py",
        "txt": "app_txt.py",
        "legacy-main": "Sentinel_Main_GUI.py",
        "legacy-v44": "Sentinel_V44_GUI.py",
        "legacy-txt": "Tiktok-Scraping-GUI.py",
    }[args.app]

    runpy.run_path(target, run_name="__main__")


if __name__ == "__main__":
    main()
