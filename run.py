import multiprocessing
from main import start  # start launches your web server
from backend.feature import hotword

if __name__ == "__main__":
    process_hotword = multiprocessing.Process(target=hotword)
    process_hotword.start()

    try:
        start()  # this must block while server is running
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        if process_hotword.is_alive():
            process_hotword.terminate()
            process_hotword.join()
        print("System terminated.")
