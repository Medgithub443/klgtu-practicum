import sys

import boot
from utils import logger
from ui.tui import main_menu


def main():
    try:
        boot.run()
        main_menu()
    except KeyboardInterrupt:
        print("\nпрервано пользователем")
        logger.info("прервано Ctrl-C")
        sys.exit(0)
    except Exception as exc:
        logger.error(f"фатальная ошибка: {exc}")
        print(f"ФАТАЛЬНО: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
